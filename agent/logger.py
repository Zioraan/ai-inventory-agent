from pathlib import Path

from api.storage import append_log_row, ensure_conversation_log


class ConversationLogger:
    def __init__(self, log_path: str | Path):
        self.log_path = Path(log_path)
        ensure_conversation_log(self.log_path)

    def log(
        self,
        actor: str,
        message: str,
        tool_call: str = "",
        timestamp: str | None = None,
    ) -> None:
        append_log_row(
            self.log_path,
            actor=actor,
            message=message,
            tool_call=tool_call,
            timestamp=timestamp,
        )
