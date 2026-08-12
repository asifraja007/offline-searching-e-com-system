from pydantic import BaseModel, Field


class ScoreBreakdown(BaseModel):
    exact: float
    prefix: float
    fuzzy: float
    semantic: float
    final: float


class ProductOut(BaseModel):
    id: int
    sku: str
    name: str
    description: str
    brand: str
    category: str
    tags: list[str]
    price: float
    image_url: str
    scores: ScoreBreakdown | None = None

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    query: str
    took_ms: float
    count: int
    results: list[ProductOut]


class HealthResponse(BaseModel):
    status: str
    database: str
    model_loaded: bool
    product_count: int
    embedding_count: int
    model_name: str


class ImportResponse(BaseModel):
    inserted: int
    updated: int
    total: int
    message: str = Field(default="Import completed without duplicates.")
