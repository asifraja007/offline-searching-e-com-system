from __future__ import annotations

import re

import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.embeddings import encode_query, load_embeddings
from app.models import Product

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(value: str) -> list[str]:
    return TOKEN_RE.findall(value.lower())


def exact_score(query: str, product: Product) -> float:
    q = query.strip().lower()
    name = product.name.lower()
    brand = product.brand.lower()
    category = product.category.lower()
    # Handle both string (SQLite) and list (PostgreSQL) tags
    if isinstance(product.tags, list):
        tags_str = ' '.join(product.tags)
    elif isinstance(product.tags, str):
        # Convert pipe-separated or comma-separated tags to space-separated
        tags_str = product.tags.replace("|", " ").replace(",", " ")
    else:
        tags_str = ""
    haystack = f"{name} {brand} {category} {tags_str}".lower()

    if q == name or q == brand or q == category:
        return 1.0
    if q and q in name:
        return 0.85
    tokens = tokenize(q)
    if tokens and all(token in haystack for token in tokens):
        return 0.7
    return 0.0


def prefix_score(query: str, product: Product) -> float:
    tokens = tokenize(query)
    if not tokens:
        return 0.0
    words = tokenize(f"{product.name} {product.brand} {product.category}")
    hits = 0
    for token in tokens:
        if any(word.startswith(token) or token.startswith(word[: max(3, len(word) // 2)]) for word in words):
            hits += 1
    return hits / len(tokens)


def combined_score(exact: float, prefix: float, fuzzy: float, semantic: float) -> float:
    """Weighted ranking that is not a raw library dump.

    Exact and prefix keep typo-free catalog lookups on top.
    Fuzzy recovers misspellings via pg_trgm.
    Semantic recovers intent ("something to carry my laptop").
    """
    return round(
        0.30 * exact + 0.15 * prefix + 0.25 * fuzzy + 0.30 * semantic,
        4,
    )


def cosine_top_k(query_vec: np.ndarray, ids: np.ndarray, vectors: np.ndarray, k: int = 80) -> dict[int, float]:
    scores = vectors @ query_vec
    k = min(k, len(scores))
    if k == 0:
        return {}
    top_idx = np.argpartition(scores, -k)[-k:]
    top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]
    return {int(ids[i]): float(max(0.0, scores[i])) for i in top_idx}


def fuzzy_candidates(db: Session, query: str, limit: int = 80) -> dict[int, float]:
    """Find candidate products using fuzzy matching.
    
    For PostgreSQL: uses pg_trgm extension
    For SQLite: uses LIKE operator
    """
    tokens = [token for token in tokenize(query) if len(token) >= 3]
    
    # Check if using PostgreSQL or SQLite
    is_postgresql = "postgresql" in settings.database_url.lower()
    
    if is_postgresql:
        # PostgreSQL fuzzy matching
        db.execute(text("SELECT set_limit(0.12)"))
        token_likes = " OR ".join(
            f"name ILIKE :t{i} OR brand ILIKE :t{i} OR category ILIKE :t{i}" for i in range(len(tokens))
        )
        extra = f" OR ({token_likes})" if token_likes else ""
        sql = text(
            f"""
            SELECT id,
                   GREATEST(
                       similarity(name, :q),
                       similarity(brand, :q),
                       similarity(category, :q),
                       similarity(array_to_string(tags, ' '), :q),
                       word_similarity(:q, name)
                   ) AS fuzzy
            FROM products
            WHERE name % :q
               OR brand % :q
               OR category % :q
               OR array_to_string(tags, ' ') % :q
               OR name ILIKE :like
               OR brand ILIKE :like
               OR category ILIKE :like
               OR description ILIKE :like
               {extra}
            ORDER BY fuzzy DESC
            LIMIT :limit
            """
        )
        params = {"q": query, "like": f"%{query}%", "limit": limit}
        for i, token in enumerate(tokens):
            params[f"t{i}"] = f"%{token}%"
        rows = db.execute(sql, params).mappings().all()
        return {int(row["id"]): float(row["fuzzy"] or 0.0) for row in rows}
    else:
        # SQLite fallback using LIKE operator
        candidates: dict[int, float] = {}
        q_lower = query.lower()
        like_pattern = f"%{q_lower}%"
        
        # Query products matching the search query
        sql = text(
            """
            SELECT id, name, brand, category, tags, description
            FROM products
            WHERE LOWER(name) LIKE :like
               OR LOWER(brand) LIKE :like
               OR LOWER(category) LIKE :like
               OR LOWER(description) LIKE :like
            LIMIT :limit
            """
        )
        rows = db.execute(sql, {"like": like_pattern, "limit": limit}).mappings().all()
        
        for row in rows:
            # Simple scoring based on where the match was found
            fuzzy_score = 0.0
            if query.lower() in row["name"].lower():
                fuzzy_score += 0.4
            if query.lower() in row["brand"].lower():
                fuzzy_score += 0.3
            if query.lower() in row["category"].lower():
                fuzzy_score += 0.2
            if query.lower() in row["description"].lower():
                fuzzy_score += 0.1
            
            candidates[int(row["id"])] = min(fuzzy_score, 1.0)
        
        return candidates



def search_products(db: Session, query: str, limit: int) -> list[tuple[Product, dict[str, float]]]:
    query = query.strip()
    if not query:
        return []

    try:
        fuzzy_map = fuzzy_candidates(db, query)
        semantic_map: dict[int, float] = {}
        packed = load_embeddings()
        if packed is not None:
            ids, vectors = packed
            query_vec = encode_query(query)
            semantic_map = cosine_top_k(query_vec, ids, vectors)

        candidate_ids = set(fuzzy_map) | set(semantic_map)
        if not candidate_ids:
            return []

        products = db.query(Product).filter(Product.id.in_(candidate_ids)).all()
        ranked: list[tuple[Product, dict[str, float]]] = []
        for product in products:
            exact = exact_score(query, product)
            prefix = prefix_score(query, product)
            fuzzy = fuzzy_map.get(product.id, 0.0)
            semantic = semantic_map.get(product.id, 0.0)
            final = combined_score(exact, prefix, fuzzy, semantic)
            ranked.append(
                (
                    product,
                    {
                        "exact": round(exact, 4),
                        "prefix": round(prefix, 4),
                        "fuzzy": round(fuzzy, 4),
                        "semantic": round(semantic, 4),
                        "final": final,
                    },
                )
            )

        ranked.sort(key=lambda item: item[1]["final"], reverse=True)
        return ranked[:limit]
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise
