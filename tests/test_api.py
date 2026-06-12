from pathlib import Path

from api.services import InventoryService
from api.storage import load_products


def test_get_inventory_returns_catalog(client, products_csv: Path):
    from api.storage import load_products

    expected_count = len(load_products(products_csv))
    response = client.get("/inventory")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == expected_count
    assert len(payload["items"]) == expected_count


def test_post_inventory_creates_product(client, products_csv: Path):
    response = client.post(
        "/inventory",
        json={
            "name": "Cinnamon Syrup",
            "quantity": 12,
            "unit": "bottle",
            "location": "downtown",
        },
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["message"] == "Product created successfully."
    assert payload["item"]["name"] == "Cinnamon Syrup"
    assert payload["item"]["downtown_quantity"] == 12
    assert payload["item"]["riverside_quantity"] == 0
    assert payload["item"]["unit"] == "bottles"

    reloaded = load_products(products_csv)
    assert any(product.name == "Cinnamon Syrup" for product in reloaded)


def test_post_inventory_rejects_duplicate(client):
    payload = {
        "name": "Oat Milk",
        "quantity": 5,
        "unit": "cartons",
        "location": "riverside",
    }
    response = client.post("/inventory", json=payload)
    assert response.status_code == 409
    body = response.json()
    assert body["error"] == "duplicate_product"
    assert "Oat Milk" in body["message"]


def test_patch_inventory_updates_stock(client, products_csv: Path):
    response = client.patch(
        "/inventory/5",
        json={"location": "riverside", "delta_value": -4},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["updated_location"] == "riverside"
    assert payload["delta_value"] == -4
    assert payload["item"]["riverside_quantity"] == 16

    reloaded = load_products(products_csv)
    oat_milk = next(product for product in reloaded if product.id == 5)
    assert oat_milk.riverside_quantity == 16


def test_patch_inventory_clamps_to_zero(client):
    response = client.patch(
        "/inventory/15",
        json={"location": "downtown", "delta_value": -100},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["item"]["downtown_quantity"] == 0
    assert payload["warning"] is not None


def test_patch_inventory_returns_404_for_missing_product(client):
    response = client.patch(
        "/inventory/999",
        json={"location": "downtown", "delta_value": 1},
    )
    assert response.status_code == 404
    assert response.json()["error"] == "product_not_found"


def test_get_store_alerts(client):
    response = client.get(
        "/inventory/alerts",
        params={"scope": "store", "location": "downtown", "threshold": 10},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["scope"] == "store"
    assert payload["location"] == "downtown"
    assert "running low at Downtown" in payload["message"]
    assert any(item["name"] == "Matcha Powder" for item in payload["items"])


def test_get_company_alerts(client):
    response = client.get(
        "/inventory/alerts",
        params={"scope": "company", "threshold": 10},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["scope"] == "company"
    assert "low across the company" in payload["message"]
    assert any(item["name"] == "Decaf Coffee Beans" for item in payload["items"])


def test_products_persist_across_service_reload(products_csv: Path):
    service = InventoryService(products_path=products_csv, default_threshold=10)
    from api.schemas import CreateProductRequest

    service.create_product(
        CreateProductRequest(
            name="Persistence Test",
            quantity=7,
            unit="units",
            location="riverside",
        )
    )

    reloaded_service = InventoryService(products_path=products_csv, default_threshold=10)
    items = reloaded_service.list_inventory().items
    assert any(item.name == "Persistence Test" for item in items)
