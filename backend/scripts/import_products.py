from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.db import SessionLocal  # noqa: E402
from app.importer import ensure_schema, import_products  # noqa: E402


def main() -> None:
    db = SessionLocal()
    try:
        ensure_schema(db)
        inserted, updated, total = import_products(db)
        print(f"inserted={inserted} updated={updated} total={total}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
