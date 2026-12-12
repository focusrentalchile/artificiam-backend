from pydantic import BaseModel


class DashboardSummary(BaseModel):
    contact_requests_total: int
    contact_requests_new: int
    posts_total: int
    products_published: int
    users_active: int
