from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import StaffUser, get_product_service
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])
ServiceDep = Annotated[ProductService, Depends(get_product_service)]


@router.get("", response_model=list[ProductRead])
def list_products(_: StaffUser, service: ServiceDep):
    return service.list()


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, _: StaffUser, service: ServiceDep):
    return service.create(payload)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, _: StaffUser, service: ServiceDep):
    return service.get(product_id)


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(product_id: int, payload: ProductUpdate, _: StaffUser, service: ServiceDep):
    return service.update(product_id, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, _: StaffUser, service: ServiceDep) -> None:
    service.delete(product_id)
