from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings


def product_text(name: str, description: str, brand: str, category: str, tags: list[str] | str) -> str:
    """Convert tags to string, handling both list and string formats"""
    if isinstance(tags, str):
        # For SQLite, tags are stored as pipe-separated string
        tag_str = tags.replace("|", " ")
    else:
        # For PostgreSQL, tags are stored as list
        tag_str = " ".join(tags or [])
    return f"{name}. {brand} {category}. {description}. {tag_str}"


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model)


def encode_query(query: str) -> np.ndarray:
    vector = get_model().encode([query], normalize_embeddings=True, convert_to_numpy=True)
    return vector[0].astype(np.float32)


def encode_texts(texts: list[str], batch_size: int = 64) -> np.ndarray:
    vectors = get_model().encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    )
    return vectors.astype(np.float32)


def embeddings_paths() -> tuple[Path, Path]:
    directory = Path(settings.embeddings_dir)
    directory.mkdir(parents=True, exist_ok=True)
    return directory / "product_ids.npy", directory / "vectors.npy"


def save_embeddings(product_ids: np.ndarray, vectors: np.ndarray) -> None:
    ids_path, vec_path = embeddings_paths()
    np.save(ids_path, product_ids)
    np.save(vec_path, vectors)


def load_embeddings() -> tuple[np.ndarray, np.ndarray] | None:
    ids_path, vec_path = embeddings_paths()
    if not ids_path.exists() or not vec_path.exists():
        return None
    return np.load(ids_path), np.load(vec_path)
