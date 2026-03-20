# Web Intelligence - 网页信息采集与分析系统

基于 **Scrapling** 和 **Agent-Reach** 的可扩展网页信息采集与 LLM 分析框架。

## 功能特性

- 🌐 **多平台采集** - 支持普通网页、Jina Reader、Twitter、YouTube 等
- 🤖 **LLM 分析** - 语义分析、设计策略生成
- 🔌 **插件化架构** - 采集器、分析器、报告器均可扩展
- ⚡ **并发采集** - 异步并发提升效率
- 💾 **智能缓存** - 避免重复采集
- 📊 **多格式输出** - Markdown、JSON 等

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
export ANTHROPIC_API_KEY="your-api-key"
```

### 3. 运行示例任务

```bash
python main.py tasks/example.yaml
```

## 项目结构

```
├── config.yaml              # 全局配置
├── tasks/                   # 任务定义
│   └── example.yaml
├── models.py                # 数据模型
├── pipeline.py              # 核心流水线
├── collectors/              # 采集器（可扩展）
│   ├── base.py
│   ├── jina.py             # Jina Reader
│   ├── web.py              # Scrapling
│   └── social.py           # Agent-Reach 工具
├── analyzers/               # 分析器（可扩展）
│   ├── base.py
│   ├── semantic.py         # 语义分析
│   └── design_strategy.py  # 设计策略
├── llm/                     # LLM 抽象层
│   ├── base.py
│   └── claude.py
├── reporters/               # 报告生成器
│   ├── base.py
│   └── markdown.py
└── storage/                 # 存储层
    └── cache.py
```

## 使用指南

### 创建任务配置

在 `tasks/` 目录创建 YAML 文件：

```yaml
task_id: my-task
name: 任务名称
description: 任务描述
keywords:
  - 关键词1
  - 关键词2
analyzer: semantic  # semantic 或 design_strategy
output_dir: output
max_concurrent: 3

sources:
  - url: https://example.com
    platform: jina
  - url: https://example.com/product
    platform: web
    css_selectors:
      title: "h1::text"
      content: ".content::text"
```

### 扩展采集器

```python
from collectors.base import BaseCollector
from models import SourceConfig, CollectedItem

class MyCollector(BaseCollector):
    name = "my_platform"

    async def collect(self, source: SourceConfig) -> CollectedItem:
        # 实现采集逻辑
        return CollectedItem(...)
```

在 `pipeline.py` 中注册：

```python
self.register_collector(MyCollector())
```

### 扩展分析器

```python
from analyzers.base import BaseAnalyzer
from models import AnalysisResult, TaskConfig

class MyAnalyzer(BaseAnalyzer):
    name = "my_analyzer"

    async def analyze(self, items, config):
        # 实现分析逻辑
        return AnalysisResult(...)
```

## 配置说明

### config.yaml

```yaml
llm:
  provider: claude
  model: claude-opus-4-6
  api_key: ${ANTHROPIC_API_KEY}

cache:
  enabled: true
  dir: .cache
  ttl: 86400

collectors:
  max_concurrent: 5
  timeout: 30
```

## 命令行选项

```bash
python main.py <task.yaml> [options]

Options:
  --config CONFIG    全局配置文件 (默认: config.yaml)
  --no-cache         禁用缓存
```

## 依赖项目

- [Scrapling](https://github.com/D4Vinci/Scrapling) - 强大的网页爬虫框架
- [Agent-Reach](https://github.com/Panniantong/Agent-Reach) - AI Agent 互联网工具集

## License

MIT
