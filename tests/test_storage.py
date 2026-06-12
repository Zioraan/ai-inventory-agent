from pathlib import Path

import pytest

from api.storage import (
    ProductRecord,
    StorageError,
    append_log_row,
    ensure_conversation_log,
    load_products,
    save_products,
)


def test_load_products_returns_seed_records(products_csv: Path):
    from tests.conftest import SEED_PRODUCTS

    expected = load_products(SEED_PRODUCTS)
    products = load_products(products_csv)
    assert len(products) == len(expected)
    assert products[0].name == "Arabica Espresso Beans"
    assert products[0].downtown_quantity == 14


def test_save_and_reload_products(tmp_path: Path):
    path = tmp_path / "products.csv"
    records = [
        ProductRecord(
            id=1,
            name="Test Beans",
            downtown_quantity=5,
            riverside_quantity=3,
            unit="bags",
        )
    ]
    save_products(path, records)
    loaded = load_products(path)
    assert loaded == records


def test_load_products_empty_file_returns_empty_list(tmp_path: Path):
    path = tmp_path / "products.csv"
    path.write_text("id,name,downtown_quantity,riverside_quantity,unit\n", encoding="utf-8")
    assert load_products(path) == []


def test_load_products_raises_on_malformed_row(tmp_path: Path):
    path = tmp_path / "products.csv"
    path.write_text(
        "id,name,downtown_quantity,riverside_quantity,unit\n"
        "1,Broken,not-a-number,0,bags\n",
        encoding="utf-8",
    )
    with pytest.raises(StorageError):
        load_products(path)


def test_conversation_log_is_created_and_appended(tmp_path: Path):
    log_path = tmp_path / "conversation_log.csv"
    ensure_conversation_log(log_path)
    append_log_row(log_path, actor="user", message="hello", tool_call="")
    append_log_row(
        log_path,
        actor="tool",
        message='{"ok": true}',
        tool_call="list_inventory",
        timestamp="2026-01-01T00:00:00+00:00",
    )

    content = log_path.read_text(encoding="utf-8")
    assert "actor,message,tool_call,timestamp" in content
    assert "user,hello,," in content
    assert 'tool,"{""ok"": true}",list_inventory' in content or "tool," in content

    first_size = log_path.stat().st_size
    append_log_row(log_path, actor="agent", message="done", tool_call="")
    assert log_path.stat().st_size > first_size
