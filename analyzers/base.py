from abc import ABC, abstractmethod
from models import CollectedItem, AnalysisResult, TaskConfig
from llm.base import BaseLLM

class BaseAnalyzer(ABC):
    name: str = "base"

    def __init__(self, llm: BaseLLM):
        self.llm = llm

    @abstractmethod
    async def analyze(self, items: list[CollectedItem], config: TaskConfig) -> AnalysisResult:
        pass

    def _format_sources(self, items: list[CollectedItem]) -> str:
        parts = []
        for i, item in enumerate(items, 1):
            if not item.is_valid:
                continue
            parts.append(f"### 来源 {i}: {item.title or item.source_url}\nURL: {item.source_url}\n\n{item.content[:3000]}")
        return "\n\n---\n\n".join(parts)
