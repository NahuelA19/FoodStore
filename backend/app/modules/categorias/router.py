from fastapi import APIRouter, Depends, status
from typing import List
from sqlmodel import Session
from app.core.database import get_session
from app.modules.categorias.schemas import CategoriaCreate, CategoriaUpdate, CategoriaResponse
from app.modules.categorias.service import CategoriaService

router = APIRouter(prefix="/categorias", tags=["Categorias"])


def get_categoria_service(session: Session = Depends(get_session)) -> CategoriaService:
    """Factory de dependencia: inyecta el servicio con su Session."""
    return CategoriaService(session)


@router.get("/", response_model=List[CategoriaResponse])
def get_categorias(svc: CategoriaService = Depends(get_categoria_service)):
    return svc.get_all()


@router.get("/{categoria_id}", response_model=CategoriaResponse)
def get_categoria(categoria_id: int, svc: CategoriaService = Depends(get_categoria_service)):
    return svc.get_by_id(categoria_id)


@router.post("/", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def create_categoria(data: CategoriaCreate, svc: CategoriaService = Depends(get_categoria_service)):
    return svc.create(data)


@router.put("/{categoria_id}", response_model=CategoriaResponse)
def update_categoria(categoria_id: int, data: CategoriaUpdate, svc: CategoriaService = Depends(get_categoria_service)):
    return svc.update(categoria_id, data)


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_categoria(categoria_id: int, svc: CategoriaService = Depends(get_categoria_service)):
    svc.delete(categoria_id)
