import anthropic
from typing import Optional
from .base import BaseLLM, LLMMessage

class ClaudeLLM(BaseLLM):
    def __init__(self, model: str = "claude-opus-4-6", api_key: Optional[str] = None):
        self.model = model
        self.client = anthropic.Anthropic(api_key=api_key)
        self.async_client = anthropic.AsyncAnthropic(api_key=api_key)

    def complete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": m.role, "content": m.content} for m in messages]
        )
        return response.content[0].text

    async def acomplete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        response = await self.async_client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": m.role, "content": m.content} for m in messages]
        )
        return response.content[0].text
