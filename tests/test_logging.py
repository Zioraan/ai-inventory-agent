import csv
from pathlib import Path

from agent.logger import ConversationLogger


def test_logger_creates_file_with_required_columns(tmp_path: Path):
    log_path = tmp_path / "conversation_log.csv"
    logger = ConversationLogger(log_path)

    logger.log(actor="user", message="hello there")
    logger.log(actor="tool", message='{"count": 1}', tool_call="list_inventory")
    logger.log(actor="agent", message="All set.")

    with log_path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 3
    assert set(rows[0].keys()) == {"actor", "message", "tool_call", "timestamp"}
    assert rows[0]["actor"] == "user"
    assert rows[0]["message"] == "hello there"
    assert rows[1]["tool_call"] == "list_inventory"


def test_logger_appends_without_overwriting(tmp_path: Path):
    log_path = tmp_path / "conversation_log.csv"
    logger = ConversationLogger(log_path)
    logger.log(actor="user", message="first")
    first_size = log_path.stat().st_size

    logger.log(actor="user", message="second")
    assert log_path.stat().st_size > first_size

    with log_path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["message"] for row in rows] == ["first", "second"]
