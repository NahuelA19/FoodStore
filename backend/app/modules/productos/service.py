from typing import List, Optional
from datetime import datetime, timezone
from fastapi import HTTPException
from sqlmodel import Session, select
from app.modules.productos.models import Producto, ProductoCategoria, ProductoIngrediente
from app.modules.productos.schemas import ProductoCreate, ProductoUpdate
from app.modules.productos.unit_of_work import ProductoUnitOfWork


class ProductoService:

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        disponible: Optional[bool] = None,
        search: Optional[str] = None
    ) -> List[Producto]:
        with ProductoUnitOfWork(self._session) as uow:
            result = uow.productos.search(
                skip=skip,
                limit=limit,
                disponible=disponible,
                search_term=search
            )
        return result

    def get_by_id(self, producto_id: int) -> Producto:
        with ProductoUnitOfWork(self._session) as uow:
            producto = uow.productos.get_by_id(producto_id)
            if not producto or producto.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
        return producto

    def create(self, data: ProductoCreate) -> Producto:
        with ProductoUnitOfWork(self._session) as uow:
            # Buscar si existe uno con el mismo nombre (reactivación automática)
            existente = uow.productos.session.exec(
                select(Producto).where(Producto.nombre == data.nombre)
            ).first()

            if existente:
                if existente.deleted_at is not None:
                    # Reactivar el producto
                    existente.deleted_at = None
                    # Actualizamos con los nuevos datos
                    update_data = data.model_dump(exclude={"categoria_ids", "ingredientes"})
                    for key, value in update_data.items():
                        setattr(existente, key, value)
                    
                    existente.updated_at = datetime.now(timezone.utc)
                    
                    # Actualizar categorías e ingredientes (links)
                    # Limpiamos los viejos
                    for link in uow.productos.get_categorias_links(existente.id):
                        uow.productos.session.delete(link)
                    for link in uow.productos.get_ingredientes_links(existente.id):
                        uow.productos.session.delete(link)
                    
                    # Agregamos los nuevos
                    for i, cat_id in enumerate(data.categoria_ids):
                        pc = ProductoCategoria(producto_id=existente.id, categoria_id=cat_id, es_principal=(i == 0))
                        uow.productos.session.add(pc)
                    for ing_link in data.ingredientes:
                        pi = ProductoIngrediente(producto_id=existente.id, ingrediente_id=ing_link.ingrediente_id, es_removible=ing_link.es_removible)
                        uow.productos.session.add(pi)

                    uow.productos.add(existente)
                    return existente
                else:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Ya existe un producto activo con el nombre '{data.nombre}'"
                    )

            producto_dict = data.model_dump(exclude={"categoria_ids", "ingredientes"})
            producto = Producto(**producto_dict)
            uow.productos.add(producto)

            # Link con Categorias
            for i, cat_id in enumerate(data.categoria_ids):
                cat = uow.categorias.get_by_id(cat_id)
                if not cat or cat.deleted_at is not None:
                    raise HTTPException(status_code=404, detail=f"Categoría {cat_id} no encontrada")
                pc = ProductoCategoria(
                    producto_id=producto.id,
                    categoria_id=cat.id,
                    es_principal=(i == 0)
                )
                uow.productos.session.add(pc)

            # Link con Ingredientes
            for ing_link in data.ingredientes:
                ing = uow.ingredientes.get_by_id(ing_link.ingrediente_id)
                if not ing:
                    raise HTTPException(status_code=404, detail=f"Ingrediente {ing_link.ingrediente_id} no encontrado")
                pi = ProductoIngrediente(
                    producto_id=producto.id,
                    ingrediente_id=ing.id,
                    es_removible=ing_link.es_removible
                )
                uow.productos.session.add(pi)

            uow.productos.session.flush()
            uow.productos.session.refresh(producto)
        return producto

    def update(self, producto_id: int, data: ProductoUpdate) -> Producto:
        with ProductoUnitOfWork(self._session) as uow:
            producto = uow.productos.get_by_id(producto_id)
            if not producto or producto.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")

            update_data = data.model_dump(exclude_unset=True, exclude={"categoria_ids", "ingredientes"})
            for key, value in update_data.items():
                setattr(producto, key, value)

            if data.categoria_ids is not None:
                links = uow.productos.get_categorias_links(producto_id)
                for link in links:
                    uow.productos.session.delete(link)

                for i, cat_id in enumerate(data.categoria_ids):
                    cat = uow.categorias.get_by_id(cat_id)
                    if not cat or cat.deleted_at is not None:
                        raise HTTPException(status_code=404, detail=f"Categoría {cat_id} no encontrada")
                    pc = ProductoCategoria(
                        producto_id=producto.id,
                        categoria_id=cat.id,
                        es_principal=(i == 0)
                    )
                    uow.productos.session.add(pc)

            if data.ingredientes is not None:
                links = uow.productos.get_ingredientes_links(producto_id)
                for link in links:
                    uow.productos.session.delete(link)

                for ing_link in data.ingredientes:
                    ing = uow.ingredientes.get_by_id(ing_link.ingrediente_id)
                    if not ing:
                        raise HTTPException(status_code=404, detail=f"Ingrediente {ing_link.ingrediente_id} no encontrado")
                    pi = ProductoIngrediente(
                        producto_id=producto.id,
                        ingrediente_id=ing.id,
                        es_removible=ing_link.es_removible
                    )
                    uow.productos.session.add(pi)

            uow.productos.add(producto)
        return producto

    def delete(self, producto_id: int):
        with ProductoUnitOfWork(self._session) as uow:
            producto = uow.productos.get_by_id(producto_id)
            if not producto or producto.deleted_at is not None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            producto.deleted_at = datetime.now(timezone.utc)
            uow.productos.add(producto)
