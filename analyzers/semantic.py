from analyzers.base import BaseAnalyzer
from models import CollectedItem, AnalysisResult, TaskConfig
from llm.base import LLMMessage

SEMANTIC_PROMPT = """你是一位专业的信息分析师。请对以下从多个网页收集的内容进行深度语义分析。

## 分析目标
关键词：{keywords}
任务描述：{description}

## 收集的内容
{sources}

## 分析要求
请生成一份结构化的语义分析报告，包含：

1. **核心主题提取** - 识别所有来源中的主要主题和子主题
2. **关键信息摘要** - 每个来源的核心观点（2-3句话）
3. **跨源关联分析** - 不同来源间的共同点、差异点和互补信息
4. **关键词语义网络** - 关键词在内容中的语义关联
5. **信息可信度评估** - 对各来源信息质量的简要评估
6. **综合结论** - 基于所有来源的综合性结论

请用 Markdown 格式输出，确保结构清晰、逻辑严密。"""

class SemanticAnalyzer(BaseAnalyzer):
    name = "semantic"

    async def analyze(self, items: list[CollectedItem], config: TaskConfig) -> AnalysisResult:
        valid_items = [i for i in items if i.is_valid]
        sources_text = self._format_sources(valid_items)

        prompt = SEMANTIC_PROMPT.format(
            keywords=", ".join(config.keywords) if config.keywords else "无特定关键词",
            description=config.description or config.name,
            sources=sources_text,
        )

        report = await self.llm.acomplete(
            [LLMMessage(role="user", content=prompt)],
            max_tokens=6000,
        )

        return AnalysisResult(
            task_id=config.task_id,
            task_name=config.name,
            analyzer_type=self.name,
            sources_count=len(items),
            valid_sources=len(valid_items),
            result={"keywords": config.keywords, "sources": [i.source_url for i in valid_items]},
            raw_report=report,
        )
