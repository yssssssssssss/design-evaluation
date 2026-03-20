import asyncio

from analyzers import DesignStrategyAnalyzer, SemanticAnalyzer
from collectors import JinaCollector, ScraplingCollector, SocialCollector
from models import AnalysisResult, CollectedItem, TaskConfig
from reporters.markdown import MarkdownReporter
from storage.cache import FileCache


class Pipeline:
    def __init__(self, config: dict):
        self.config = config
        self._collectors = {}
        self._analyzers = {}
        self._setup()

    def _create_llm(self):
        """根据配置创建对应的 LLM 客户端。"""
        llm_config = self.config.get("llm", {})
        provider = llm_config.get("provider", "claude")

        if provider == "claude":
            from llm.claude import ClaudeLLM

            return ClaudeLLM(
                model=llm_config.get("model", "claude-opus-4-6"),
                api_key=llm_config.get("api_key"),
            )

        if provider == "openai":
            from llm.openai import OpenAICompatibleLLM

            return OpenAICompatibleLLM(
                model=llm_config.get("model", "gpt-4o-mini"),
                api_key=llm_config.get("api_key"),
                base_url=llm_config.get("base_url"),
                api_style=llm_config.get("api_style", "auto"),
                timeout=llm_config.get("timeout", 180),
            )

        raise ValueError(f"不支持的 LLM provider: {provider}")

    def _setup(self):
        self.register_collector(JinaCollector())
        self.register_collector(ScraplingCollector())
        self.register_collector(SocialCollector())

        llm = self._create_llm()
        self.register_analyzer(SemanticAnalyzer(llm))
        self.register_analyzer(DesignStrategyAnalyzer(llm))

        cache_config = self.config.get("cache", {})
        if cache_config.get("enabled", True):
            self.cache = FileCache(cache_config.get("dir", ".cache"))
        else:
            self.cache = None

        self.reporter = MarkdownReporter()

    def register_collector(self, collector):
        self._collectors[collector.name] = collector

    def register_analyzer(self, analyzer):
        self._analyzers[analyzer.name] = analyzer

    async def run(self, task: TaskConfig) -> AnalysisResult:
        print(f"[Pipeline] 开始采集 {len(task.sources)} 个来源...")
        items = await self._collect_all(task)

        valid = sum(1 for item in items if item.is_valid)
        print(f"[Pipeline] 采集完成: {valid}/{len(items)} 成功")

        analyzer = self._analyzers.get(task.analyzer)
        if not analyzer:
            raise ValueError(f"未知分析器: {task.analyzer}")

        print(f"[Pipeline] 使用 {task.analyzer} 分析器进行分析...")
        result = await analyzer.analyze(items, task)

        output_path = self.reporter.save(result, task.output_dir)
        result.report_path = output_path
        print(f"[Pipeline] 报告已保存: {output_path}")

        return result

    async def _collect_all(self, task: TaskConfig) -> list[CollectedItem]:
        semaphore = asyncio.Semaphore(task.max_concurrent)

        async def collect_one(source):
            async with semaphore:
                cache_key = f"{source.platform}:{source.url}"
                if self.cache:
                    cached = self.cache.get(cache_key)
                    if cached:
                        return CollectedItem(**cached)

                collector = self._collectors.get(source.platform)
                if not collector:
                    collector = self._collectors.get("jina")

                if task.keywords and not source.keywords:
                    source = source.model_copy(update={"keywords": task.keywords})

                item = await collector.collect(source)

                if self.cache and item.is_valid:
                    self.cache.set(cache_key, item.model_dump(mode="json"))

                return item

        tasks = [collect_one(source) for source in task.sources]
        return await asyncio.gather(*tasks)
