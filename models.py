from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class Platform(str, Enum):
    WEB = "web"
    JINA = "jina"
    TWITTER = "twitter"
    YOUTUBE = "youtube"
    RSS = "rss"


class SourceConfig(BaseModel):
    url: str
    platform: Platform = Platform.JINA
    keywords: list[str] = []
    css_selectors: dict[str, str] = {}
    metadata: dict[str, Any] = {}


class CollectedItem(BaseModel):
    source_url: str
    platform: str
    title: str = ""
    content: str
    keywords_matched: list[str] = []
    collected_at: datetime = Field(default_factory=datetime.now)
    metadata: dict[str, Any] = {}
    error: Optional[str] = None

    @property
    def is_valid(self) -> bool:
        return self.error is None and bool(self.content)


class TaskConfig(BaseModel):
    task_id: str
    name: str
    description: str = ""
    sources: list[SourceConfig]
    keywords: list[str] = []
    analyzer: str = "semantic"
    output_dir: str = "output"
    max_concurrent: int = 5


class AnalysisResult(BaseModel):
    task_id: str
    task_name: str
    analyzer_type: str
    sources_count: int
    valid_sources: int
    result: dict[str, Any]
    raw_report: str
    created_at: datetime = Field(default_factory=datetime.now)
    report_path: Optional[str] = None
