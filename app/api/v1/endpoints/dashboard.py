from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import StaffUser, get_dashboard_service
from app.schemas.dashboard import DashboardSummary
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_summary(_: StaffUser, service: Annotated[DashboardService, Depends(get_dashboard_service)]):
    return service.summary()
