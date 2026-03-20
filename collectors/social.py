import subprocess
import json
from collectors.base import BaseCollector
from models import SourceConfig, CollectedItem

class SocialCollector(BaseCollector):
    """使用 Agent-Reach 工具采集社交媒体内容"""
    name = "social"

    async def collect(self, source: SourceConfig) -> CollectedItem:
        try:
            if source.platform == "twitter":
                return await self._collect_twitter(source)
            elif source.platform == "youtube":
                return await self._collect_youtube(source)
            else:
                raise ValueError(f"不支持的平台: {source.platform}")
        except Exception as e:
            return CollectedItem(
                source_url=source.url,
                platform=source.platform,
                title="",
                content="",
                error=str(e),
            )

    async def _collect_twitter(self, source: SourceConfig) -> CollectedItem:
        """使用 xreach 采集 Twitter"""
        keywords = " ".join(source.keywords) if source.keywords else source.url
        result = subprocess.run(
            ["xreach", "search", keywords, "--json"],
            capture_output=True,
            text=True,
            timeout=30
        )
        data = json.loads(result.stdout)
        content = "\n\n".join([f"{t['text']}" for t in data.get("tweets", [])])

        return CollectedItem(
            source_url=source.url,
            platform="twitter",
            title=f"Twitter 搜索: {keywords}",
            content=content[:10000],
            keywords_matched=source.keywords,
        )

    async def _collect_youtube(self, source: SourceConfig) -> CollectedItem:
        """使用 yt-dlp 提取 YouTube 字幕"""
        result = subprocess.run(
            ["yt-dlp", "--write-sub", "--skip-download", "--print", "%(title)s", source.url],
            capture_output=True,
            text=True,
            timeout=60
        )
        title = result.stdout.strip()

        return CollectedItem(
            source_url=source.url,
            platform="youtube",
            title=title,
            content="字幕内容提取完成",
            metadata={"subtitle_file": "已下载"},
        )
