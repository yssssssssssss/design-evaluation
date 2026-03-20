import json
from typing import Optional

import httpx

from .base import BaseLLM, LLMMessage


class OpenAICompatibleLLM(BaseLLM):
    """兼容 OpenAI 风格接口，优先使用 Responses API。"""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        api_style: str = "auto",
        timeout: float = 60.0,
    ):
        self.model = model
        self.api_key = api_key
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.api_style = api_style
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _split_messages(self, messages: list[LLMMessage]) -> tuple[Optional[str], str]:
        instructions = "\n\n".join(
            message.content for message in messages if message.role in {"system", "developer"}
        ) or None

        non_system_messages = [
            message for message in messages if message.role not in {"system", "developer"}
        ]
        if len(non_system_messages) == 1 and non_system_messages[0].role == "user":
            return instructions, non_system_messages[0].content

        conversation = []
        for message in non_system_messages:
            conversation.append(f"{message.role}: {message.content}")
        return instructions, "\n\n".join(conversation)

    def _parse_sse_text(self, raw_text: str) -> str:
        event_name = None
        delta_parts: list[str] = []

        for line in raw_text.splitlines():
            if line.startswith("event:"):
                event_name = line.split(":", 1)[1].strip()
                continue

            if not line.startswith("data:"):
                continue

            data_str = line.split(":", 1)[1].strip()
            if not data_str or data_str == "[DONE]":
                continue

            try:
                payload = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            if event_name == "response.output_text.delta":
                delta = payload.get("delta")
                if delta:
                    delta_parts.append(delta)
            elif event_name == "response.output_text.done":
                text = payload.get("text")
                if text:
                    return text
            elif event_name == "response.completed":
                response = payload.get("response", {})
                text = self._extract_text_from_response_json(response)
                if text:
                    return text

        return "".join(delta_parts)

    def _extract_text_from_response_json(self, payload: dict) -> str:
        if not isinstance(payload, dict):
            return ""

        output_text = payload.get("output_text")
        if output_text:
            return output_text

        output = payload.get("output", []) or []
        text_parts: list[str] = []
        for item in output:
            for content in item.get("content", []) or []:
                text = content.get("text")
                if text:
                    text_parts.append(text)
        return "".join(text_parts)

    def _create_responses_payload(self, messages: list[LLMMessage], max_tokens: int) -> dict:
        instructions, input_text = self._split_messages(messages)
        payload = {
            "model": self.model,
            "input": input_text,
            "max_output_tokens": max_tokens,
        }
        if instructions:
            payload["instructions"] = instructions
        return payload

    def _create_chat_payload(self, messages: list[LLMMessage], max_tokens: int) -> dict:
        return {
            "model": self.model,
            "messages": [{"role": message.role, "content": message.content} for message in messages],
            "max_tokens": max_tokens,
        }

    def _request_responses(self, messages: list[LLMMessage], max_tokens: int) -> str:
        url = f"{self.base_url}/responses"
        payload = self._create_responses_payload(messages, max_tokens)
        response = httpx.post(url, headers=self._headers(), json=payload, timeout=self.timeout)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "")
        if "text/event-stream" in content_type or response.text.startswith("event:"):
            return self._parse_sse_text(response.text)

        data = response.json()
        return self._extract_text_from_response_json(data)

    async def _arequest_responses(self, messages: list[LLMMessage], max_tokens: int) -> str:
        url = f"{self.base_url}/responses"
        payload = self._create_responses_payload(messages, max_tokens)
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=self._headers(), json=payload)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "")
        if "text/event-stream" in content_type or response.text.startswith("event:"):
            return self._parse_sse_text(response.text)

        data = response.json()
        return self._extract_text_from_response_json(data)

    def _request_chat_completions(self, messages: list[LLMMessage], max_tokens: int) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = self._create_chat_payload(messages, max_tokens)
        response = httpx.post(url, headers=self._headers(), json=payload, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"] or ""

    async def _arequest_chat_completions(self, messages: list[LLMMessage], max_tokens: int) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = self._create_chat_payload(messages, max_tokens)
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=self._headers(), json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"] or ""

    def complete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        if self.api_style == "responses":
            return self._request_responses(messages, max_tokens)
        if self.api_style == "chat_completions":
            return self._request_chat_completions(messages, max_tokens)

        try:
            return self._request_responses(messages, max_tokens)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 404:
                raise
        return self._request_chat_completions(messages, max_tokens)

    async def acomplete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        if self.api_style == "responses":
            return await self._arequest_responses(messages, max_tokens)
        if self.api_style == "chat_completions":
            return await self._arequest_chat_completions(messages, max_tokens)

        try:
            return await self._arequest_responses(messages, max_tokens)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 404:
                raise
        return await self._arequest_chat_completions(messages, max_tokens)
