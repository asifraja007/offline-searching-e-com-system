from __future__ import annotations

import sys
from pathlib import Path
from time import perf_counter

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.embeddings import encode_texts, product_text, save_embeddings  # noqa: E402
from app.models import Product, ProductEmbedding  # noqa: E402


def main() -> None:
    db = SessionLocal()
    try:
        products = db.query(Product).order_by(Product.id).all()
        if not products:
            raise SystemExit("No products found. Run import_products.py first.")

        existing = db.query(ProductEmbedding).count()
        ids_path = Path(settings.embeddings_dir) / "vectors.npy"
        if existing == len(products) and ids_path.exists():
            print(f"Embeddings already present for {existing} products. Skipping.")
            return

        texts = [
            product_text(p.name, p.description, p.brand, p.category, p.tags) for p in products
        ]
        started = perf_counter()
        vectors = encode_texts(texts)
        elapsed = perf_counter() - started
        ids = np.array([p.id for p in products], dtype=np.int32)
        save_embeddings(ids, vectors)

        for product, vector in zip(products, vectors):
            row = db.get(ProductEmbedding, product.id)
            payload = vector.tobytes()
            if row:
                row.embedding = payload
                row.model_name = settings.embedding_model
            else:
                db.add(
                    ProductEmbedding(
                        product_id=product.id,
                        embedding=payload,
                        model_name=settings.embedding_model,
                    )
                )
        db.commit()
        print(f"Generated embeddings for {len(products)} products in {elapsed:.1f}s")
        print(f"Vector shape={vectors.shape} dtype={vectors.dtype}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
