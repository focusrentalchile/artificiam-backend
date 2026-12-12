from sqlalchemy import select

from app.models import Role
from app.repositories.base import SqlAlchemyRepository


class RoleRepository(SqlAlchemyRepository[Role]):
    model = Role

    def get_by_code(self, code: str) -> Role | None:
        return self.session.scalar(select(Role).where(Role.code == code))

    def list_all(self) -> list[Role]:
        return list(self.session.scalars(select(Role).order_by(Role.role_id)))
