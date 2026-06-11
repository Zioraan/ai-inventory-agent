import os
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("GROQ_API_KEY", "test-key-for-pytest")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SEED_PRODUCTS = PROJECT_ROOT / "data" / "products.csv"


@pytest.fixture
def products_csv(tmp_path: Path) -> Path:
    destination = tmp_path / "products.csv"
    shutil.copy(SEED_PRODUCTS, destination)
    return destination


@pytest.fixture
def inventory_service(products_csv: Path):
    from api.services import InventoryService

    return InventoryService(products_path=products_csv, default_threshold=10)


@pytest.fixture
def client(products_csv: Path):
    import api.app as app_module
    from api.services import InventoryService

    app_module.inventory_service = InventoryService(
        products_path=products_csv,
        default_threshold=10,
    )
    return TestClient(app_module.app)
