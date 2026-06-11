from fastapi import FastAPI

from api.routes import router
from api.services import InventoryService
from config.settings import get_settings

settings = get_settings()
inventory_service = InventoryService(
    products_path=settings.products_csv_path,
    default_threshold=settings.low_stock_threshold,
)

app = FastAPI(title="AI Inventory Agent API")
app.include_router(router)
