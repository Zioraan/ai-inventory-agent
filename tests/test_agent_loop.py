import json
from types import SimpleNamespace
from unittest.mock import MagicMock

from agent.client import GroqChatClient
from agent.logger import ConversationLogger
from agent.loop import AgentLoop
from agent.tools import execute_tool


class FakeResponse:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload
        self.text = json.dumps(payload)

    def json(self):
        return self._payload


class FakeHttpClient:
    def get(self, url: str, params=None):
        if url.endswith("/inventory/alerts"):
            return FakeResponse(
                200,
                {
                    "scope": params["scope"],
                    "threshold": params.get("threshold", 10),
                    "message": "These products are running low at Downtown.",
                    "items": [],
                },
            )
        return FakeResponse(200, {"items": [], "count": 0})

    def post(self, url: str, json=None):
        return FakeResponse(
            201,
            {
                "message": "Product created successfully.",
                "item": {
                    "id": 99,
                    "name": json["name"],
                    "downtown_quantity": json["quantity"],
                    "riverside_quantity": 0,
                    "unit": json["unit"],
                },
            },
        )

    def patch(self, url: str, json=None):
        return FakeResponse(
            200,
            {
                "message": "Stock updated successfully.",
                "item": {
                    "id": 5,
                    "name": "Oat Milk",
                    "downtown_quantity": 28,
                    "riverside_quantity": 16,
                    "unit": "cartons",
                },
                "updated_location": json["location"],
                "delta_value": json["delta_value"],
            },
        )


def _make_completion(content: str | None = None, tool_calls=None):
    message = SimpleNamespace(content=content, tool_calls=tool_calls or [])
    choice = SimpleNamespace(message=message)
    return SimpleNamespace(choices=[choice])


def test_execute_tool_list_inventory():
    client = FakeHttpClient()
    result = execute_tool("list_inventory", {}, client, "http://127.0.0.1:8000")
    payload = json.loads(result)
    assert payload["status_code"] == 200
    assert payload["body"]["count"] == 0


def test_agent_loop_runs_tool_then_returns_final_response(tmp_path):
    log_path = tmp_path / "conversation_log.csv"
    logger = ConversationLogger(log_path)

    tool_call = SimpleNamespace(
        id="call_1",
        type="function",
        function=SimpleNamespace(
            name="list_inventory",
            arguments="{}",
        ),
    )

    chat_client = MagicMock(spec=GroqChatClient)
    chat_client.chat_with_tools.side_effect = [
        _make_completion(content=None, tool_calls=[tool_call]),
        _make_completion(content="Here is the current inventory."),
    ]

    agent = AgentLoop(
        chat_client=chat_client,
        logger=logger,
        api_base_url="http://127.0.0.1:8000",
        http_client=FakeHttpClient(),
    )

    result = agent.run_turn("What do we have in stock?")
    assert result.message == "Here is the current inventory."
    assert len(result.tables) == 0
    assert chat_client.chat_with_tools.call_count == 2
    assert any(message["role"] == "tool" for message in agent.messages)

    with log_path.open(encoding="utf-8") as handle:
        content = handle.read()
    assert "user" in content
    assert "list_inventory" in content
    assert "agent" in content


def test_agent_loop_handles_invalid_tool_arguments(tmp_path):
    log_path = tmp_path / "conversation_log.csv"
    logger = ConversationLogger(log_path)

    tool_call = SimpleNamespace(
        id="call_bad",
        type="function",
        function=SimpleNamespace(
            name="update_stock",
            arguments='{"product_id": "bad", "location": "downtown", "delta_value": 1}',
        ),
    )

    chat_client = MagicMock(spec=GroqChatClient)
    chat_client.chat_with_tools.side_effect = [
        _make_completion(content=None, tool_calls=[tool_call]),
        _make_completion(content="I could not apply that stock update."),
    ]

    agent = AgentLoop(
        chat_client=chat_client,
        logger=logger,
        api_base_url="http://127.0.0.1:8000",
        http_client=FakeHttpClient(),
    )

    result = agent.run_turn("Update stock")
    assert "could not apply" in result.message.lower()
