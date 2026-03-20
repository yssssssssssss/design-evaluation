from analyzers.base import BaseAnalyzer
from models import CollectedItem, AnalysisResult, TaskConfig
from llm.base import LLMMessage

DESIGN_STRATEGY_PROMPT = """你是一位资深的设计策略师。请基于以下收集的市场信息和竞品分析，制定具体的设计策略。

## 任务背景
{description}
关键词：{keywords}

## 参考信息
{sources}

## 输出要求
请生成一份完整的设计策略报告，包含：

1. **市场洞察** - 从收集信息中提炼的核心市场趋势
2. **用户需求分析** - 目标用户的核心需求和痛点
3. **竞品设计分析** - 竞品的设计特点、优劣势
4. **设计机会点** - 基于分析发现的设计机会
5. **设计策略建议**
   - 视觉风格方向
   - 交互设计原则
   - 信息架构建议
   - 差异化设计要素
6. **优先级排序** - 按影响力和可行性排序的设计行动清单
7. **风险与注意事项**

请用 Markdown 格式输出，确保策略具体可执行。"""

class DesignStrategyAnalyzer(BaseAnalyzer):
    name = "design_strategy"

    async def analyze(self, items: list[CollectedItem], config: TaskConfig) -> AnalysisResult:
        valid_items = [i for i in items if i.is_valid]
        sources_text = self._format_sources(valid_items)

        prompt = DESIGN_STRATEGY_PROMPT.format(
            keywords=", ".join(config.keywords) if config.keywords else "无特定关键词",
            description=config.description or config.name,
            sources=sources_text,
        )

        report = await self.llm.acomplete(
            [LLMMessage(role="user", content=prompt)],
            max_tokens=8000,
        )

        return AnalysisResult(
            task_id=config.task_id,
            task_name=config.name,
            analyzer_type=self.name,
            sources_count=len(items),
            valid_sources=len(valid_items),
            result={"keywords": config.keywords},
            raw_report=report,
        )
