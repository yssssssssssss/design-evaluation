from abc import ABC, abstractmethod
from pydantic import BaseModel

class LLMMessage(BaseModel):
    role: str  # user, assistant, system
    content: str

class BaseLLM(ABC):
    @abstractmethod
    def complete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        pass

    @abstractmethod
    async def acomplete(self, messages: list[LLMMessage], max_tokens: int = 4096) -> str:
        pass
