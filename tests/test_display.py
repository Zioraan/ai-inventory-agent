import json

from agent.display import build_table_from_tool_result


def test_build_inventory_table_from_tool_result():
    tool_result = json.dumps(
        {
            "status_code": 200,
            "body": {
                "count": 2,
                "items": [
                    {
                        "id": 1,
                        "name": "Oat Milk",
                        "downtown_quantity": 28,
                        "riverside_quantity": 20,
                        "unit": "cartons",
                    },
                    {
                        "id": 2,
                        "name": "Napkins",
                        "downtown_quantity": 1800,
                        "riverside_quantity": 1400,
                        "unit": "sheets",
                    },
                ],
            },
        }
    )

    table = build_table_from_tool_result("list_inventory", tool_result)
    assert table is not None
    assert table.title == "Inventory (2 products)"


def test_build_store_alerts_table_from_tool_result():
    tool_result = json.dumps(
        {
            "status_code": 200,
            "body": {
                "scope": "store",
                "location": "downtown",
                "threshold": 10,
                "message": "These products are running low at Downtown.",
                "items": [
                    {
                        "id": 15,
                        "name": "Matcha Powder",
                        "quantity": 4,
                        "unit": "tins",
                    }
                ],
            },
        }
    )

    table = build_table_from_tool_result("get_low_stock_alerts", tool_result)
    assert table is not None
    assert "Downtown" in table.title
