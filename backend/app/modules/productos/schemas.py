from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

from app.modules.categorias.schemas import CategoriaResponse
from app.modules.ingredientes.schemas import IngredienteResponse

class IngredienteLink(BaseModel):
    ingrediente_id: int
    es_removible: bool = False

class ProductoBase(BaseModel):
    nombre: str = Field(..., max_length=150)
    descripcion: Optional[str] = Field(default=None, max_length=500)
    precio_base: Decimal = Field(..., ge=0)
    imagenes_url: Optional[List[str]] = None
    stock_cantidad: int = Field(default=0, ge=0)
    disponible: bool = True

class ProductoCreate(ProductoBase):
    categoria_ids: List[int] = Field(..., min_length=1, description="Debe tener al menos una categoría")
    ingredientes: List[IngredienteLink] = []

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, max_length=150)
    descripcion: Optional[str] = Field(default=None, max_length=500)
    precio_base: Optional[Decimal] = Field(None, ge=0)
    imagenes_url: Optional[List[str]] = None
    stock_cantidad: Optional[int] = Field(None, ge=0)
    disponible: Optional[bool] = None
    categoria_ids: Optional[List[int]] = Field(None, min_length=1)
    ingredientes: Optional[List[IngredienteLink]] = None

class ProductoResponse(ProductoBase):
    id: int
    created_at: datetime
    updated_at: datetime
    categorias: List[CategoriaResponse] = []
    ingredientes: List[IngredienteResponse] = []

    model_config = ConfigDict(from_attributes=True)
