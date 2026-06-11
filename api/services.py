from dataclasses import dataclass
from pathlib import Path

from api.schemas import (
    AlertItemCompany,
    AlertItemStore,
    AlertsResponseCompany,
    AlertsResponseStore,
    CreateProductRequest,
    CreateProductResponse,
    InventoryListResponse,
    ProductItem,
    UpdateStockRequest,
    UpdateStockResponse,
)
from api.storage import ProductRecord, load_products, save_products

CANONICAL_UNITS = {
    "bag": "bags",
    "bags": "bags",
    "carton": "cartons",
    "cartons": "cartons",
    "gallon": "gallons",
    "gallons": "gallons",
    "bottle": "bottles",
    "bottles": "bottles",
    "tin": "tins",
    "tins": "tins",
    "sachet": "sachets",
    "sachets": "sachets",
    "cup": "cups",
    "cups": "cups",
    "lid": "lids",
    "lids": "lids",
    "sleeve": "sleeves",
    "sleeves": "sleeves",
    "sheet": "sheets",
    "sheets": "sheets",
    "stick": "sticks",
    "sticks": "sticks",
    "packet": "packets",
    "packets": "packets",
    "unit": "units",
    "units": "units",
}

VALID_LOCATIONS = {"downtown", "riverside"}


@dataclass
class ServiceError(Exception):
    error: str
    message: str
    status_code: int = 400


class InventoryService:
    def __init__(self, products_path: str | Path, default_threshold: float = 10):
        self.products_path = Path(products_path)
        self.default_threshold = default_threshold

    def _load(self) -> list[ProductRecord]:
        return load_products(self.products_path)

    def _save(self, products: list[ProductRecord]) -> None:
        save_products(self.products_path, products)

    @staticmethod
    def normalize_location(location: str) -> str:
        normalized = location.strip().lower()
        if normalized not in VALID_LOCATIONS:
            raise ServiceError(
                error="invalid_location",
                message="Location must be one of: downtown, riverside.",
                status_code=400,
            )
        return normalized

    @staticmethod
    def normalize_unit(unit: str) -> str:
        normalized = unit.strip().lower()
        canonical = CANONICAL_UNITS.get(normalized)
        if canonical is None:
            raise ServiceError(
                error="invalid_unit",
                message="Unit could not be normalized to a supported canonical value.",
                status_code=400,
            )
        return canonical

    @staticmethod
    def _to_product_item(record: ProductRecord) -> ProductItem:
        return ProductItem(**record.to_dict())

    def list_inventory(self) -> InventoryListResponse:
        items = [self._to_product_item(product) for product in self._load()]
        return InventoryListResponse(items=items, count=len(items))

    def create_product(self, request: CreateProductRequest) -> CreateProductResponse:
        location = self.normalize_location(request.location)
        unit = self.normalize_unit(request.unit)
        name = request.name.strip()

        if not name:
            raise ServiceError(
                error="invalid_name",
                message="Product name is required.",
                status_code=400,
            )

        products = self._load()
        for product in products:
            if product.name.lower() == name.lower():
                raise ServiceError(
                    error="duplicate_product",
                    message=f"{product.name} is already being tracked.",
                    status_code=409,
                )

        next_id = max((product.id for product in products), default=0) + 1
        downtown_quantity = request.quantity if location == "downtown" else 0
        riverside_quantity = request.quantity if location == "riverside" else 0

        record = ProductRecord(
            id=next_id,
            name=name,
            downtown_quantity=downtown_quantity,
            riverside_quantity=riverside_quantity,
            unit=unit,
        )
        products.append(record)
        self._save(products)

        return CreateProductResponse(
            message="Product created successfully.",
            item=self._to_product_item(record),
        )

    def update_stock(
        self, product_id: int, request: UpdateStockRequest
    ) -> UpdateStockResponse:
        location = self.normalize_location(request.location)
        products = self._load()

        for index, product in enumerate(products):
            if product.id != product_id:
                continue

            warning = None
            if location == "downtown":
                new_quantity = product.downtown_quantity + request.delta_value
                if new_quantity < 0:
                    warning = (
                        f"Stock for {product.name} at Downtown was clamped to 0 "
                        f"because the update would have driven quantity negative."
                    )
                    new_quantity = 0
                product.downtown_quantity = new_quantity
            else:
                new_quantity = product.riverside_quantity + request.delta_value
                if new_quantity < 0:
                    warning = (
                        f"Stock for {product.name} at Riverside was clamped to 0 "
                        f"because the update would have driven quantity negative."
                    )
                    new_quantity = 0
                product.riverside_quantity = new_quantity

            products[index] = product
            self._save(products)

            message = "Stock updated successfully."
            if warning:
                message = f"{message} {warning}"

            return UpdateStockResponse(
                message=message,
                item=self._to_product_item(product),
                updated_location=location,
                delta_value=request.delta_value,
                warning=warning,
            )

        raise ServiceError(
            error="product_not_found",
            message=f"No product was found for id {product_id}.",
            status_code=404,
        )

    def get_alerts(
        self,
        scope: str,
        location: str | None = None,
        threshold: float | None = None,
    ) -> AlertsResponseStore | AlertsResponseCompany:
        threshold_value = self.default_threshold if threshold is None else threshold
        products = self._load()

        if scope == "store":
            if not location:
                raise ServiceError(
                    error="missing_location",
                    message="A store location is required for this operation.",
                    status_code=400,
                )
            normalized_location = self.normalize_location(location)
            items: list[AlertItemStore] = []
            for product in products:
                quantity = (
                    product.downtown_quantity
                    if normalized_location == "downtown"
                    else product.riverside_quantity
                )
                if quantity < threshold_value:
                    items.append(
                        AlertItemStore(
                            id=product.id,
                            name=product.name,
                            quantity=quantity,
                            unit=product.unit,
                        )
                    )

            display_location = normalized_location.capitalize()
            return AlertsResponseStore(
                scope="store",
                location=normalized_location,
                threshold=threshold_value,
                message=f"These products are running low at {display_location}.",
                items=items,
            )

        if scope == "company":
            items = []
            for product in products:
                total_quantity = product.downtown_quantity + product.riverside_quantity
                if total_quantity < threshold_value:
                    items.append(
                        AlertItemCompany(
                            id=product.id,
                            name=product.name,
                            downtown_quantity=product.downtown_quantity,
                            riverside_quantity=product.riverside_quantity,
                            total_quantity=total_quantity,
                            unit=product.unit,
                        )
                    )

            return AlertsResponseCompany(
                scope="company",
                threshold=threshold_value,
                message="These products are low across the company.",
                items=items,
            )

        raise ServiceError(
            error="invalid_scope",
            message="Scope must be one of: store, company.",
            status_code=400,
        )
