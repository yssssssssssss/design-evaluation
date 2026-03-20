from abc import ABC, abstractmethod
from models import AnalysisResult

class BaseReporter(ABC):
    @abstractmethod
    def save(self, result: AnalysisResult, output_dir: str) -> str:
        """保存报告并返回文件路径"""
        pass
