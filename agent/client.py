from typing import Any

from groq import Groq

from config.settings import Settings


class GroqChatClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = Groq(api_key=settings.groq_api_key)

    def chat_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ):
        return self.client.chat.completions.create(
            model=self.settings.groq_model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
