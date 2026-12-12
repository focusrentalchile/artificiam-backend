from sqlalchemy import or_, select

from app.models import User
from app.repositories.base import SqlAlchemyRepository


class UserRepository(SqlAlchemyRepository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email.strip().lower()))

    def search(self, search: str | None, page: int, page_size: int) -> tuple[list[User], int]:
        stmt = select(User).order_by(User.user_id.desc())
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(or_(User.full_name.ilike(pattern), User.email.ilike(pattern)))
        return self.paginate(stmt, page, page_size)
