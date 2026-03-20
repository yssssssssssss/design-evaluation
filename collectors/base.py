from abc import ABC, abstractmethod
from models import SourceConfig, CollectedItem

class BaseCollector(ABC):
    name: str = "base"

    @abstractmethod
    async def collect(self, source: SourceConfig) -> CollectedItem:
        pass

    def supports(self, platform: str) -> bool:
        return platform == self.name
