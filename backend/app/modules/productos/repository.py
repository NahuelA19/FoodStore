from typing import List, Optional
from sqlmodel import Session, select
from app.core.repository import BaseRepository
from app.modules.productos.models import Producto, ProductoCategoria, ProductoIngrediente

class ProductoRepository(BaseRepository[Producto]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Producto)

    def search(
        self,
        skip: int = 0,
        limit: int = 100,
        disponible: Optional[bool] = None,
        search_term: Optional[str] = None
    ) -> List[Producto]:
        query = select(Producto).where(Producto.deleted_at.is_(None))
        if disponible is not None:
            query = query.where(Producto.disponible == disponible)
        if search_term:
            query = query.where(Producto.nombre.ilike(f"%{search_term}%"))
        query = query.offset(skip).limit(limit)
        return self.session.exec(query).all()

    def get_categorias_links(self, producto_id: int) -> List[ProductoCategoria]:
        return self.session.exec(
            select(ProductoCategoria).where(ProductoCategoria.producto_id == producto_id)
        ).all()

    def get_ingredientes_links(self, producto_id: int) -> List[ProductoIngrediente]:
        return self.session.exec(
            select(ProductoIngrediente).where(ProductoIngrediente.producto_id == producto_id)
        ).all()
