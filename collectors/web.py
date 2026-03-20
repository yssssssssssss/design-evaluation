import asyncio
from collectors.base import BaseCollector
from models import SourceConfig, CollectedItem

class ScraplingCollector(BaseCollector):
    name = "web"

    async def collect(self, source: SourceConfig) -> CollectedItem:
        try:
            from scrapling.fetchers import Fetcher
            loop = asyncio.get_event_loop()
            page = await loop.run_in_executor(None, lambda: Fetcher.get(source.url, stealthy_headers=True))

            title = page.css("title::text").get() or ""

            if source.css_selectors:
                parts = []
                for field, selector in source.css_selectors.items():
                    values = page.css(selector).getall()
                    if values:
                        parts.append(f"## {field}\n" + "\n".join(values))
                content = "\n\n".join(parts)
            else:
                content = " ".join(page.css("p::text, h1::text, h2::text, h3::text").getall())

            keywords_matched = []
            if source.keywords:
                content_lower = content.lower()
                keywords_matched = [kw for kw in source.keywords if kw.lower() in content_lower]

            return CollectedItem(
                source_url=source.url,
                platform="web",
                title=title,
                content=content[:10000],
                keywords_matched=keywords_matched,
            )
        except Exception as e:
            return CollectedItem(
                source_url=source.url,
                platform="web",
                title="",
                content="",
                error=str(e),
            )
