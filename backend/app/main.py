from time import perf_counter

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.embeddings import get_model, load_embeddings
from app.importer import ensure_schema, import_products, normalize_tags
from app.models import Product, ProductEmbedding
from app.schemas import HealthResponse, ImportResponse, ProductOut, ScoreBreakdown, SearchResponse
from app.search import search_products

app = FastAPI(title="Offline Intelligent Product Search", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    db = next(get_db())
    try:
        ensure_schema(db)
    finally:
        db.close()
    get_model()
    load_embeddings()


@app.get("/health", response_model=HealthResponse)
def health(db: Session = Depends(get_db)) -> HealthResponse:
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:
        database = "error"
    product_count = db.query(func.count(Product.id)).scalar() or 0
    embedding_count = db.query(func.count(ProductEmbedding.product_id)).scalar() or 0
    model_ok = True
    try:
        get_model()
    except Exception:
        model_ok = False
    return HealthResponse(
        status="ok" if database == "ok" and model_ok else "degraded",
        database=database,
        model_loaded=model_ok,
        product_count=product_count,
        embedding_count=embedding_count,
        model_name=settings.embedding_model,
    )


@app.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(default=None, ge=1, le=20),
    db: Session = Depends(get_db),
) -> SearchResponse:
    started = perf_counter()
    rows = search_products(db, q, limit or settings.search_limit)
    results = [
        ProductOut(
            id=product.id,
            sku=product.sku,
            name=product.name,
            description=product.description,
            brand=product.brand,
            category=product.category,
            tags=normalize_tags(product.tags),
            price=float(product.price),
            image_url=product.image_url,
            scores=ScoreBreakdown(**scores),
        )
        for product, scores in rows
    ]
    return SearchResponse(
        query=q,
        took_ms=round((perf_counter() - started) * 1000, 2),
        count=len(results),
        results=results,
    )


@app.get("/products/{product_id}", response_model=ProductOut)
def product_details(product_id: int, db: Session = Depends(get_db)) -> ProductOut:
    product = db.query(Product).filter(Product.id == product_id).one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductOut(
        id=product.id,
        sku=product.sku,
        name=product.name,
        description=product.description,
        brand=product.brand,
        category=product.category,
        tags=normalize_tags(product.tags),
        price=float(product.price),
        image_url=product.image_url,
    )


@app.post("/import", response_model=ImportResponse)
def import_catalog(db: Session = Depends(get_db)) -> ImportResponse:
    ensure_schema(db)
    inserted, updated, total = import_products(db)
    return ImportResponse(inserted=inserted, updated=updated, total=total)
