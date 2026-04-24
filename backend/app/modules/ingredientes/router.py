from fastapi import APIRouter, Depends, status
from typing import List
from sqlmodel import Session
from app.core.database import get_session
from app.modules.ingredientes.schemas import IngredienteCreate, IngredienteUpdate, IngredienteResponse
from app.modules.ingredientes.service import IngredienteService

router = APIRouter(prefix="/ingredientes", tags=["Ingredientes"])


def get_ingrediente_service(session: Session = Depends(get_session)) -> IngredienteService:
    return IngredienteService(session)


@router.get("/", response_model=List[IngredienteResponse])
def get_ingredientes(svc: IngredienteService = Depends(get_ingrediente_service)):
    return svc.get_all()


@router.get("/{ingrediente_id}", response_model=IngredienteResponse)
def get_ingrediente(ingrediente_id: int, svc: IngredienteService = Depends(get_ingrediente_service)):
    return svc.get_by_id(ingrediente_id)


@router.post("/", response_model=IngredienteResponse, status_code=status.HTTP_201_CREATED)
def create_ingrediente(data: IngredienteCreate, svc: IngredienteService = Depends(get_ingrediente_service)):
    return svc.create(data)


@router.put("/{ingrediente_id}", response_model=IngredienteResponse)
def update_ingrediente(ingrediente_id: int, data: IngredienteUpdate, svc: IngredienteService = Depends(get_ingrediente_service)):
    return svc.update(ingrediente_id, data)


@router.delete("/{ingrediente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ingrediente(ingrediente_id: int, svc: IngredienteService = Depends(get_ingrediente_service)):
    svc.delete(ingrediente_id)
