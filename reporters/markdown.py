from pathlib import Path
from datetime import datetime
from reporters.base import BaseReporter
from models import AnalysisResult

class MarkdownReporter(BaseReporter):
    def save(self, result: AnalysisResult, output_dir: str = "output") -> str:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{result.task_id}_{result.analyzer_type}_{timestamp}.md"
        filepath = output_path / filename

        content = self._build_markdown(result)
        filepath.write_text(content, encoding="utf-8")

        return str(filepath)

    def _build_markdown(self, result: AnalysisResult) -> str:
        header = f"""# {result.task_name} - 分析报告

> **分析类型**: {result.analyzer_type}
> **生成时间**: {result.created_at.strftime("%Y-%m-%d %H:%M:%S")}
> **数据来源**: {result.valid_sources}/{result.sources_count} 个有效来源

---

"""
        return header + result.raw_report
