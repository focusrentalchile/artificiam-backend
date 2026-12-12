from sqlalchemy import or_, select

from app.models import Post
from app.repositories.base import SqlAlchemyRepository


class PostRepository(SqlAlchemyRepository[Post]):
    model = Post

    def get_by_slug(self, slug: str) -> Post | None:
        return self.session.scalar(select(Post).where(Post.slug == slug))

    def slug_exists(self, slug: str, exclude_post_id: int | None = None) -> bool:
        stmt = select(Post.post_id).where(Post.slug == slug)
        if exclude_post_id is not None:
            stmt = stmt.where(Post.post_id != exclude_post_id)
        return self.session.scalar(stmt.limit(1)) is not None

    def search(self, search: str | None, page: int, page_size: int) -> tuple[list[Post], int]:
        stmt = select(Post).order_by(Post.created_at.desc(), Post.post_id.desc())
        if search:
            term = f"%{search.strip()}%"
            stmt = stmt.where(or_(Post.title.ilike(term), Post.keywords.ilike(term)))
        return self.paginate(stmt, page, page_size)
