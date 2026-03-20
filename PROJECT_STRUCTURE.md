# 项目结构说明

## 目录树

```
design-evaluation/
├── README.md                    # 项目说明文档
├── PRD.md                       # 产品需求文档
├── QUICKSTART.md                # 快速开始指南
├── PROJECT_STRUCTURE.md         # 本文件 - 项目结构说明
├── requirements.txt             # Python 依赖
├── config.yaml                  # 全局配置
├── .gitignore                   # Git 忽略规则
│
├── models.py                    # 核心数据模型（Pydantic）
├── pipeline.py                  # 主流水线编排器
├── main.py                      # CLI 入口
│
├── tasks/                       # 任务配置目录
│   ├── example.yaml            # 示例任务（语义分析）
│   └── design-strategy.yaml    # 设计策略分析任务
│
├── collectors/                  # 数据采集层（可扩展）
│   ├── __init__.py
│   ├── base.py                 # 采集器基类
│   ├── jina.py                 # Jina Reader 采集器
│   ├── web.py                  # Scrapling 网页采集器
│   └── social.py               # 社交媒体采集器（Agent-Reach）
│
├── analyzers/                   # 分析层（可扩展）
│   ├── __init__.py
│   ├── base.py                 # 分析器基类
│   ├── semantic.py             # 语义分析器（Phase 1）
│   └── design_strategy.py      # 设计策略分析器（Phase 2）
│
├── llm/                         # LLM 抽象层
│   ├── __init__.py
│   ├── base.py                 # LLM 提供商基类
│   └── claude.py               # Claude API 实现
│
├── reporters/                   # 报告生成层
│   ├── __init__.py
│   ├── base.py                 # 报告器基类
│   └── markdown.py             # Markdown 报告生成器
│
├── storage/                     # 存储层
│   ├── __init__.py
│   └── cache.py                # 文件缓存实现
│
├── .cache/                      # 缓存目录（自动创建）
└── output/                      # 输出目录（自动创建）
```

---

## 核心模块说明

### 1. 数据模型层 (`models.py`)

定义了系统的核心数据结构：

- **Platform** - 支持的平台枚举（web, jina, twitter, youtube, rss）
- **SourceConfig** - 数据源配置
- **CollectedItem** - 采集结果
- **TaskConfig** - 任务配置
- **AnalysisResult** - 分析结果

### 2. 采集层 (`collectors/`)

**插件化设计**，每个采集器继承 `BaseCollector`：

| 采集器 | 说明 | 依赖 |
|--------|------|------|
| `JinaCollector` | 使用 Jina Reader API 快速转换网页为 Markdown | httpx |
| `ScraplingCollector` | 使用 Scrapling 进行精准网页抓取，支持 CSS 选择器 | scrapling |
| `SocialCollector` | 使用 Agent-Reach 工具采集社交媒体（Twitter、YouTube） | subprocess |

**扩展方式**：
```python
class MyCollector(BaseCollector):
    name = "my_platform"
    async def collect(self, source: SourceConfig) -> CollectedItem:
        # 实现采集逻辑
        pass
```

### 3. 分析层 (`analyzers/`)

**插件化设计**，每个分析器继承 `BaseAnalyzer`：

| 分析器 | 说明 | 阶段 |
|--------|------|------|
| `SemanticAnalyzer` | 语义分析：主题提取、信息摘要、跨源关联 | Phase 1 |
| `DesignStrategyAnalyzer` | 设计策略：市场洞察、竞品分析、设计建议 | Phase 2 |

**扩展方式**：
```python
class MyAnalyzer(BaseAnalyzer):
    name = "my_analyzer"
    async def analyze(self, items, config) -> AnalysisResult:
        # 实现分析逻辑
        pass
```

### 4. LLM 层 (`llm/`)

**提供商抽象**，支持多种 LLM：

- `BaseLLM` - 抽象基类
- `ClaudeLLM` - Claude API 实现（当前）
- 未来可扩展：`OpenAILLM`, `OllamaLLM` 等

### 5. 流水线 (`pipeline.py`)

**核心编排器**，负责：
1. 注册和管理采集器、分析器
2. 并发采集数据（带缓存）
3. 调用分析器生成报告
4. 保存输出结果

### 6. 存储层 (`storage/`)

- `FileCache` - 基于文件的缓存系统，避免重复采集

---

## 数据流

```
┌──────────────┐
│ Task Config  │ (YAML)
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────┐
│         Pipeline                 │
│  ┌────────────────────────────┐  │
│  │ 1. 并发采集（多个 Collector）│  │
│  │    - 检查缓存               │  │
│  │    - 选择采集器             │  │
│  │    - 异步采集               │  │
│  └────────────────────────────┘  │
│               │                  │
│               ▼                  │
│  ┌────────────────────────────┐  │
│  │ 2. LLM 分析（Analyzer）     │  │
│  │    - 格式化输入             │  │
│  │    - 调用 LLM               │  │
│  │    - 生成结构化结果         │  │
│  └────────────────────────────┘  │
│               │                  │
│               ▼                  │
│  ┌────────────────────────────┐  │
│  │ 3. 生成报告（Reporter）     │  │
│  │    - Markdown 格式          │  │
│  │    - 保存到 output/         │  │
│  └────────────────────────────┘  │
└──────────────────────────────────┘
       │
       ▼
┌──────────────┐
│ Report (MD)  │
└──────────────┘
```

---

## 配置文件

### `config.yaml` - 全局配置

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

### `tasks/*.yaml` - 任务配置

```yaml
task_id: my-task
name: 任务名称
description: 任务描述
keywords: [关键词1, 关键词2]
analyzer: semantic  # 或 design_strategy
output_dir: output
max_concurrent: 3

sources:
  - url: https://example.com
    platform: jina
    keywords: [可选关键词]
  - url: https://example.com/page
    platform: web
    css_selectors:
      title: "h1::text"
      content: ".content::text"
```

---

## 扩展点

### 1. 添加新的采集器

1. 在 `collectors/` 创建新文件
2. 继承 `BaseCollector`
3. 实现 `collect()` 方法
4. 在 `pipeline.py` 中注册

### 2. 添加新的分析器

1. 在 `analyzers/` 创建新文件
2. 继承 `BaseAnalyzer`
3. 实现 `analyze()` 方法
4. 定义 prompt 模板
5. 在 `pipeline.py` 中注册

### 3. 添加新的 LLM 提供商

1. 在 `llm/` 创建新文件
2. 继承 `BaseLLM`
3. 实现 `complete()` 和 `acomplete()` 方法
4. 在 `pipeline.py` 中配置

### 4. 添加新的报告格式

1. 在 `reporters/` 创建新文件
2. 继承 `BaseReporter`
3. 实现 `save()` 方法

---

## 依赖关系

```
main.py
  └─> pipeline.py
       ├─> collectors/*.py
       │    └─> models.py
       ├─> analyzers/*.py
       │    ├─> models.py
       │    └─> llm/*.py
       ├─> reporters/*.py
       │    └─> models.py
       └─> storage/*.py
```

---

## 使用流程

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置环境变量**
   ```bash
   export ANTHROPIC_API_KEY="your-key"
   ```

3. **创建任务配置**
   ```bash
   cp tasks/example.yaml tasks/my-task.yaml
   # 编辑 my-task.yaml
   ```

4. **运行任务**
   ```bash
   python main.py tasks/my-task.yaml
   ```

5. **查看报告**
   ```bash
   cat output/my-task-001_semantic_*.md
   ```

---

## 开发建议

1. **测试新采集器**
   - 先在 Python REPL 中测试
   - 确保返回 `CollectedItem` 格式正确
   - 处理异常情况

2. **调试 LLM Prompt**
   - 在 `analyzers/` 中修改 prompt 模板
   - 使用小数据集测试
   - 检查输出格式

3. **性能优化**
   - 调整 `max_concurrent` 参数
   - 启用缓存（默认开启）
   - 使用 `--no-cache` 强制刷新

4. **错误处理**
   - 检查 `CollectedItem.error` 字段
   - 查看控制台输出
   - 验证 URL 可访问性

---

## 下一步

- 阅读 [README.md](README.md) 了解功能特性
- 阅读 [PRD.md](PRD.md) 了解产品规划
- 阅读 [QUICKSTART.md](QUICKSTART.md) 快速上手
- 运行示例任务验证环境
