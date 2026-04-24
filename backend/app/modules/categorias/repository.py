from typing import List
from sqlmodel import Session, select
from app.core.repository import BaseRepository
from app.modules.categorias.models import Categoria

class CategoriaRepository(BaseRepository[Categoria]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Categoria)

    def get_active(self, skip: int = 0, limit: int = 100) -> List[Categoria]:
        return self.session.exec(
            select(Categoria)
            .where(Categoria.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        ).all()
