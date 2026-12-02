from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.config import settings

# Use PostgreSQL-specific types only if using PostgreSQL
if "postgresql" in settings.database_url.lower():
    from sqlalchemy.dialects.postgresql import ARRAY, BYTEA
    ArrayType = ARRAY(Text)
    ByteaType = BYTEA
else:
    # For SQLite, use String and LargeBinary
    from sqlalchemy import LargeBinary
    # For SQLite, we'll store arrays as JSON strings, but for now use Text
    ArrayType = Text  # Will store as comma-separated or JSON
    ByteaType = LargeBinary


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    brand: Mapped[str] = mapped_column(String(128), nullable=False)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    tags: Mapped[str] = mapped_column(ArrayType, nullable=False, default="")  # Store as text for SQLite
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    image_url: Mapped[str] = mapped_column(String(512), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    embedding = relationship("ProductEmbedding", back_populates="product", uselist=False)


class ProductEmbedding(Base):
    __tablename__ = "product_embeddings"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    embedding: Mapped[bytes] = mapped_column(ByteaType, nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="embedding")
