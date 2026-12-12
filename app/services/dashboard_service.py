from app.domain.enums import ContactRequestStatus
from app.models import ContactRequest, Product, User
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    def summary(self) -> DashboardSummary:
        return DashboardSummary(
            contact_requests_total=self._uow.contact_requests.count(),
            contact_requests_new=self._uow.contact_requests.count(
                ContactRequest.status == ContactRequestStatus.NEW
            ),
            posts_total=self._uow.posts.count(),
            products_published=self._uow.products.count(Product.is_published.is_(True)),
            users_active=self._uow.users.count(User.is_active.is_(True)),
        )
