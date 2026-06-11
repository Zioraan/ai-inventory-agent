from typing import Literal, Union

from pydantic import BaseModel, Field


class ProductItem(BaseModel):
    id: int
    name: str
    downtown_quantity: float
    riverside_quantity: float
    unit: str


class InventoryListResponse(BaseModel):
    items: list[ProductItem]
    count: int


class CreateProductRequest(BaseModel):
    name: str
    quantity: float
    unit: str
    location: str


class CreateProductResponse(BaseModel):
    message: str
    item: ProductItem


class UpdateStockRequest(BaseModel):
    location: str
    delta_value: float


class UpdateStockResponse(BaseModel):
    message: str
    item: ProductItem
    updated_location: str
    delta_value: float
    warning: str | None = None


class AlertItemStore(BaseModel):
    id: int
    name: str
    quantity: float
    unit: str


class AlertItemCompany(BaseModel):
    id: int
    name: str
    downtown_quantity: float
    riverside_quantity: float
    total_quantity: float
    unit: str


class AlertsResponseStore(BaseModel):
    scope: Literal["store"]
    location: str
    threshold: float
    message: str
    items: list[AlertItemStore]


class AlertsResponseCompany(BaseModel):
    scope: Literal["company"]
    threshold: float
    message: str
    items: list[AlertItemCompany]


AlertsResponse = Union[AlertsResponseStore, AlertsResponseCompany]


class ErrorResponse(BaseModel):
    error: str
    message: str
