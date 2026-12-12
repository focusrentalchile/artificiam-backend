from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    contact_requests,
    dashboard,
    posts,
    products,
    public,
    site_settings,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(public.router)
api_router.include_router(contact_requests.router)
api_router.include_router(posts.router)
api_router.include_router(site_settings.router)
api_router.include_router(products.router)
api_router.include_router(users.router)
api_router.include_router(dashboard.router)
