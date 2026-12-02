from __future__ import annotations

import csv
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Product

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "products.csv"


def parse_tags(raw: str) -> list[str]:
    return [part.strip() for part in raw.split("|") if part.strip()]


def normalize_tags(tags: list[str] | str) -> list[str]:
    if isinstance(tags, list):
        return tags
    if isinstance(tags, str):
        return parse_tags(tags)
    return []


def format_tags_for_db(tags: list[str]) -> str | list[str]:
    """Format tags for database storage.
    
    PostgreSQL: return as list (will be stored as ARRAY)
    SQLite: return as pipe-separated string
    """
    if "postgresql" in settings.database_url.lower():
        return tags
    else:
        # For SQLite, store as pipe-separated string
        return "|".join(tags)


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
            tags = parse_tags(row.get("tags", ""))
            payload = {
                "name": row["name"].strip(),
                "description": row["description"].strip(),
                "brand": row["brand"].strip(),
                "category": row["category"].strip(),
                "tags": format_tags_for_db(tags),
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
    """Create schema using SQLAlchemy ORM instead of raw SQL for database compatibility"""
    from app.db import engine, Base
    from app.config import settings
    
    # For SQLite, use SQLAlchemy ORM to create tables
    if "sqlite" in settings.database_url.lower():
        Base.metadata.create_all(bind=engine)
    else:
        # For PostgreSQL, use raw SQL schema
        sql_path = Path(__file__).resolve().parents[1] / "sql" / "001_init.sql"
        statements = [chunk.strip() for chunk in sql_path.read_text(encoding="utf-8").split(";") if chunk.strip()]
        for statement in statements:
            db.execute(text(statement))
        db.commit()
