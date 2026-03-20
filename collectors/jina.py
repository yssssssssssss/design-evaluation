import httpx
from collectors.base import BaseCollector
from models import SourceConfig, CollectedItem

class JinaCollector(BaseCollector):
    name = "jina"

    async def collect(self, source: SourceConfig) -> CollectedItem:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(f"https://r.jina.ai/{source.url}")
                content = resp.text

            lines = content.split('\n')
            title = lines[0].lstrip('#').strip() if lines else ""

            keywords_matched = []
            if source.keywords:
                content_lower = content.lower()
                keywords_matched = [kw for kw in source.keywords if kw.lower() in content_lower]

            return CollectedItem(
                source_url=source.url,
                platform="jina",
                title=title,
                content=content[:10000],
                keywords_matched=keywords_matched,
            )
        except Exception as e:
            return CollectedItem(
                source_url=source.url,
                platform="jina",
                title="",
                content="",
                error=str(e),
            )
