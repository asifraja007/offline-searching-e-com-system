from __future__ import annotations

import csv
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import Product

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "products.csv"


def parse_tags(raw: str) -> list[str]:
    return [part.strip() for part in raw.split("|") if part.strip()]


def import_products(db: Session, csv_path: Path | None = None) -> tuple[int, int, int]:
    path = csv_path or CSV_PATH
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    inserted = 0
    updated = 0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            sku = row["sku"].strip()
            payload = {
                "name": row["name"].strip(),
                "description": row["description"].strip(),
                "brand": row["brand"].strip(),
                "category": row["category"].strip(),
                "tags": parse_tags(row.get("tags", "")),
                "price": float(row["price"]),
                "image_url": row["image_url"].strip(),
            }
            existing = db.query(Product).filter(Product.sku == sku).one_or_none()
            if existing:
                for key, value in payload.items():
                    setattr(existing, key, value)
                updated += 1
            else:
                db.add(Product(sku=sku, **payload))
                inserted += 1
        db.commit()

    total = db.query(Product).count()
    return inserted, updated, total


def ensure_schema(db: Session) -> None:
    sql_path = Path(__file__).resolve().parents[1] / "sql" / "001_init.sql"
    statements = [chunk.strip() for chunk in sql_path.read_text(encoding="utf-8").split(";") if chunk.strip()]
    for statement in statements:
        db.execute(text(statement))
    db.commit()
