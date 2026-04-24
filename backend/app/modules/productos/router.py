from fastapi import APIRouter, Depends, status, Query
from typing import List, Optional, Annotated
from sqlmodel import Session
from app.core.database import get_session
from app.modules.productos.schemas import ProductoCreate, ProductoUpdate, ProductoResponse
from app.modules.productos.service import ProductoService

router = APIRouter(prefix="/productos", tags=["Productos"])


def get_producto_service(session: Session = Depends(get_session)) -> ProductoService:
    """Factory de dependencia: inyecta el servicio con su Session."""
    return ProductoService(session)


@router.get("/", response_model=List[ProductoResponse])
def get_productos(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    disponible: Optional[bool] = None,
    search: Optional[str] = None,
    svc: ProductoService = Depends(get_producto_service)
):
    return svc.get_all(skip=skip, limit=limit, disponible=disponible, search=search)


@router.get("/{producto_id}", response_model=ProductoResponse)
def get_producto(producto_id: int, svc: ProductoService = Depends(get_producto_service)):
    return svc.get_by_id(producto_id)


@router.post("/", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
def create_producto(data: ProductoCreate, svc: ProductoService = Depends(get_producto_service)):
    return svc.create(data)


@router.put("/{producto_id}", response_model=ProductoResponse)
def update_producto(producto_id: int, data: ProductoUpdate, svc: ProductoService = Depends(get_producto_service)):
    return svc.update(producto_id, data)


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_producto(producto_id: int, svc: ProductoService = Depends(get_producto_service)):
    svc.delete(producto_id)
