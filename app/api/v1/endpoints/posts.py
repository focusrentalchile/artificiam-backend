from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status

from app.api.deps import PaginationDep, StaffUser, get_post_service
from app.schemas.common import Page
from app.schemas.post import PostCreate, PostRead, PostUpdate
from app.services.media_storage import save_post_cover
from app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])
PostServiceDep = Annotated[PostService, Depends(get_post_service)]


@router.get("", response_model=Page[PostRead])
def list_posts(
    _: StaffUser, service: PostServiceDep, pagination: PaginationDep, search: str | None = None
):
    return service.list(search, pagination.page, pagination.page_size)


@router.post("/cover-image")
async def upload_cover_image(_: StaffUser, file: UploadFile = File(...)) -> dict[str, str]:
    url = await save_post_cover(file)
    return {"url": url}


@router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreate, user: StaffUser, service: PostServiceDep):
    return service.create(payload, author_user_id=user.user_id)


@router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: int, _: StaffUser, service: PostServiceDep):
    return service.get(post_id)


@router.put("/{post_id}", response_model=PostRead)
def update_post(post_id: int, payload: PostUpdate, _: StaffUser, service: PostServiceDep):
    return service.update(post_id, payload)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, _: StaffUser, service: PostServiceDep) -> None:
    service.delete(post_id)
