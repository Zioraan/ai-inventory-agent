from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from api.schemas import (
    CreateProductRequest,
    ErrorResponse,
    UpdateStockRequest,
)
from api.services import InventoryService, ServiceError

router = APIRouter()


def get_inventory_service() -> InventoryService:
    from api.app import inventory_service

    return inventory_service


@router.get("/inventory")
def list_inventory(service: InventoryService = Depends(get_inventory_service)):
    return service.list_inventory()


@router.post("/inventory", status_code=201)
def create_product(
    request: CreateProductRequest,
    service: InventoryService = Depends(get_inventory_service),
):
    try:
        return service.create_product(request)
    except ServiceError as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(error=exc.error, message=exc.message).model_dump(),
        )


@router.patch("/inventory/{product_id}")
def update_stock(
    product_id: int,
    request: UpdateStockRequest,
    service: InventoryService = Depends(get_inventory_service),
):
    try:
        return service.update_stock(product_id, request)
    except ServiceError as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(error=exc.error, message=exc.message).model_dump(),
        )


@router.get("/inventory/alerts")
def get_alerts(
    scope: str = Query(...),
    location: str | None = Query(None),
    threshold: float | None = Query(None),
    service: InventoryService = Depends(get_inventory_service),
):
    try:
        return service.get_alerts(scope=scope, location=location, threshold=threshold)
    except ServiceError as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(error=exc.error, message=exc.message).model_dump(),
        )
