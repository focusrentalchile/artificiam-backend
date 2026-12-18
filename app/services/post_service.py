from __future__ import annotations

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.models import Post
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.common import Page
from app.schemas.post import PostCreate, PostRead, PostUpdate, PublicPostRead
from app.services.indexnow import IndexNowNotifier, blog_post_url
from app.services.slug_generator import generate_unique_slug


class PostService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow
        self._settings = get_settings()
        self._indexnow = IndexNowNotifier(self._settings)

    def list(self, search: str | None, page: int, page_size: int) -> Page[PostRead]:
        items, total = self._uow.posts.search(search, page, page_size)
        return Page[PostRead](
            items=[PostRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list_public(self, page: int, page_size: int) -> Page[PublicPostRead]:
        items, total = self._uow.posts.search(None, page, page_size)
        return Page[PublicPostRead](
            items=[PublicPostRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get(self, post_id: int) -> Post:
        post = self._uow.posts.get(post_id)
        if post is None:
            raise NotFoundError("Post", post_id)
        return post

    def get_by_slug(self, slug: str) -> Post:
        post = self._uow.posts.get_by_slug(slug)
        if post is None:
            raise NotFoundError("Post", slug)
        return post

    def create(self, data: PostCreate, author_user_id: int) -> Post:
        post = Post(
            author_user_id=author_user_id,
            title=data.title,
            slug=generate_unique_slug(data.title, self._uow.posts.slug_exists, 220),
            body=data.body,
            keywords=data.keywords,
            cover_image_url=data.cover_image_url,
            meta_title=data.meta_title,
            meta_description=data.meta_description,
        )
        self._uow.posts.add(post)
        self._uow.commit()
        self._indexnow.notify_urls([blog_post_url(self._settings, post.slug)])
        return post

    def update(self, post_id: int, data: PostUpdate) -> Post:
        post = self.get(post_id)
        if data.title != post.title:
            post.slug = generate_unique_slug(
                data.title,
                lambda slug: self._uow.posts.slug_exists(slug, exclude_post_id=post_id),
                220,
            )
        post.title = data.title
        post.body = data.body
        post.keywords = data.keywords
        post.cover_image_url = data.cover_image_url
        post.meta_title = data.meta_title
        post.meta_description = data.meta_description
        self._uow.commit()
        self._uow.session.refresh(post)
        self._indexnow.notify_urls([blog_post_url(self._settings, post.slug)])
        return post

    def delete(self, post_id: int) -> None:
        self._uow.posts.delete(self.get(post_id))
        self._uow.commit()
