from typing import List
from datetime import datetime
from fastapi import HTTPException
from sqlmodel import Session, select
from app.modules.categorias.models import Categoria
from app.modules.categorias.schemas import CategoriaCreate, CategoriaUpdate
from app.modules.categorias.unit_of_work import CategoriaUnitOfWork


class CategoriaService:

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Categoria]:
        with CategoriaUnitOfWork(self._session) as uow:
            return uow.categorias.get_active(skip, limit)

    def get_by_id(self, categoria_id: int) -> Categoria:
        with CategoriaUnitOfWork(self._session) as uow:
            categoria = uow.categorias.get_by_id(categoria_id)
            if not categoria or categoria.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Categoría no encontrada")
        return categoria
    
    def create(self, data: CategoriaCreate) -> Categoria:
        with CategoriaUnitOfWork(self._session) as uow:
            # Buscar si ya existe una categoría con ese nombre (activa o borrada)
            existente = uow.categorias.session.exec(
                select(Categoria).where(Categoria.nombre == data.nombre)
            ).first()

            if existente:
                if existente.deleted_at is not None:
                    # Reactivar la categoría deshabilitada
                    from datetime import timezone
                    existente.deleted_at = None
                    existente.descripcion = data.descripcion
                    existente.updated_at = datetime.now(timezone.utc)
                    uow.categorias.add(existente)
                    return existente
                else:
                    # Ya existe una activa con ese nombre
                    raise HTTPException(
                        status_code=400, 
                        detail=f"Ya existe una categoría activa con el nombre '{data.nombre}'"
                    )

            # Crear nueva
            categoria = Categoria(**data.model_dump())
            uow.categorias.add(categoria)
        return categoria

    def update(self, categoria_id: int, data: CategoriaUpdate) -> Categoria:
        with CategoriaUnitOfWork(self._session) as uow:
            categoria = uow.categorias.get_by_id(categoria_id)
            if not categoria or categoria.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Categoría no encontrada")
            update_data = data.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(categoria, key, value)
            uow.categorias.add(categoria)
        return categoria

    def delete(self, categoria_id: int):
        from datetime import timezone
        with CategoriaUnitOfWork(self._session) as uow:
            categoria = uow.categorias.get_by_id(categoria_id)
            if not categoria or categoria.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Categoría no encontrada")
            categoria.deleted_at = datetime.now(timezone.utc)
            uow.categorias.add(categoria)
