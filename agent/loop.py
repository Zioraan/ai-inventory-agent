import json
from typing import Any

import httpx

from agent.client import GroqChatClient
from agent.logger import ConversationLogger
from agent.tools import TOOL_DEFINITIONS, ToolExecutionError, execute_tool

SYSTEM_PROMPT = """You are an inventory assistant for a coffee business with two stores: Downtown and Riverside.

Use the provided tools for all inventory operations. When a stock-changing request does not specify which store is affected, ask a follow-up question before calling update_stock or add_product.

Answer in direct natural language after tool use. Do not dump raw JSON unless the user explicitly asks for it.
"""


class AgentLoop:
    def __init__(
        self,
        chat_client: GroqChatClient,
        logger: ConversationLogger,
        api_base_url: str,
        http_client: httpx.Client | None = None,
    ):
        self.chat_client = chat_client
        self.logger = logger
        self.api_base_url = api_base_url.rstrip("/")
        self.http_client = http_client or httpx.Client(timeout=30.0)
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def run_turn(self, user_input: str) -> str:
        self.logger.log(actor="user", message=user_input)
        self.messages.append({"role": "user", "content": user_input})

        while True:
            try:
                completion = self.chat_client.chat_with_tools(
                    messages=self.messages,
                    tools=TOOL_DEFINITIONS,
                )
            except Exception as exc:
                error_message = f"I could not reach the language model: {exc}"
                self.logger.log(actor="agent", message=error_message)
                return error_message

            choice = completion.choices[0]
            assistant_message = choice.message
            assistant_payload = self._assistant_message_to_dict(assistant_message)
            self.messages.append(assistant_payload)

            tool_calls = getattr(assistant_message, "tool_calls", None) or []
            if not tool_calls:
                final_response = assistant_message.content or ""
                self.logger.log(actor="agent", message=final_response)
                return final_response

            for tool_call in tool_calls:
                tool_name = tool_call.function.name
                raw_arguments = tool_call.function.arguments or "{}"
                self.logger.log(
                    actor="tool",
                    message=raw_arguments,
                    tool_call=tool_name,
                )

                try:
                    tool_result = execute_tool(
                        name=tool_name,
                        arguments=raw_arguments,
                        client=self.http_client,
                        base_url=self.api_base_url,
                    )
                except ToolExecutionError as exc:
                    tool_result = json.dumps(
                        {"error": str(exc)},
                        separators=(",", ":"),
                    )

                self.logger.log(
                    actor="tool",
                    message=tool_result,
                    tool_call=tool_name,
                )
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_result,
                    }
                )

    @staticmethod
    def _assistant_message_to_dict(assistant_message: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "role": "assistant",
            "content": assistant_message.content,
        }
        tool_calls = getattr(assistant_message, "tool_calls", None)
        if tool_calls:
            payload["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": tool_call.type,
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in tool_calls
            ]
        return payload
