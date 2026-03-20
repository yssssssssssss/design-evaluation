# 🎯 项目使用演示

## 项目概览

**Web Intelligence** 是一个可扩展的网页信息采集与 LLM 分析系统，已成功创建 **32 个文件**。

---

## 📦 项目文件统计

```
✓ 21 个 Python 文件
✓ 3 个 YAML 配置
✓ 6 个 Markdown 文档
✓ 2 个其他文件（requirements.txt, .gitignore）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  总计: 32 个文件
```

---

## 🚀 三步快速开始

### 步骤 1: 安装依赖

```bash
pip install -r requirements.txt
```

**依赖包括**:
- `scrapling` - 网页爬虫框架
- `anthropic` - Claude API
- `httpx` - HTTP 客户端
- `pydantic` - 数据验证
- `pyyaml` - YAML 解析

### 步骤 2: 配置 API Key

```bash
# Linux/Mac
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows CMD
set ANTHROPIC_API_KEY=sk-ant-...

# Windows PowerShell
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 步骤 3: 运行示例

```bash
# 语义分析示例
python main.py tasks/example.yaml

# 设计策略分析示例
python main.py tasks/design-strategy.yaml
```

---

## 📝 创建自定义任务

### 示例 1: 竞品分析

创建 `tasks/competitor-analysis.yaml`:

```yaml
task_id: competitor-001
name: 竞品网站分析
description: 分析主要竞品的产品特性和用户体验
keywords:
  - 产品特性
  - 用户体验
  - 定价策略
analyzer: semantic
output_dir: output
max_concurrent: 3

sources:
  - url: https://competitor1.com
    platform: jina
  - url: https://competitor2.com
    platform: jina
  - url: https://competitor3.com/pricing
    platform: web
    css_selectors:
      pricing: ".price-card::text"
      features: ".feature-list li::text"
```

运行:
```bash
python main.py tasks/competitor-analysis.yaml
```

### 示例 2: 设计趋势研究

创建 `tasks/design-trends.yaml`:

```yaml
task_id: design-trends-001
name: 2026 设计趋势研究
description: 研究最新的设计趋势和最佳实践
keywords:
  - 设计趋势
  - UI/UX
  - 视觉设计
analyzer: design_strategy
output_dir: output
max_concurrent: 5

sources:
  - url: https://www.awwwards.com/
    platform: jina
  - url: https://dribbble.com/shots/popular
    platform: jina
  - url: https://www.behance.net/
    platform: jina
```

---

## 🔧 高级用法

### 使用 CSS 选择器精准提取

```yaml
sources:
  - url: https://example.com/product
    platform: web
    css_selectors:
      title: "h1.product-title::text"
      price: ".price-value::text"
      description: ".product-desc p::text"
      reviews: ".review-item::text"
      rating: ".rating-score::attr(data-score)"
```

### 禁用缓存强制刷新

```bash
python main.py tasks/my-task.yaml --no-cache
```

### 指定自定义配置文件

```bash
python main.py tasks/my-task.yaml --config custom-config.yaml
```

---

## 📊 输出示例

运行任务后，报告将保存在 `output/` 目录：

```
output/
├── example-001_semantic_20260320_143022.md
├── design-strategy-001_design_strategy_20260320_150315.md
└── competitor-001_semantic_20260320_162045.md
```

### 报告结构

```markdown
# 任务名称 - 分析报告

> **分析类型**: semantic
> **生成时间**: 2026-03-20 14:30:22
> **数据来源**: 3/3 个有效来源

---

## 核心主题提取
...

## 关键信息摘要
...

## 跨源关联分析
...

## 综合结论
...
```

---

## 🔌 扩展功能

### 添加新的采集器

1. 创建 `collectors/rss_collector.py`:

```python
import feedparser
from collectors.base import BaseCollector
from models import SourceConfig, CollectedItem

class RSSCollector(BaseCollector):
    name = "rss"

    async def collect(self, source: SourceConfig) -> CollectedItem:
        feed = feedparser.parse(source.url)

        entries = []
        for entry in feed.entries[:10]:
            entries.append(f"## {entry.title}\n{entry.summary}")

        return CollectedItem(
            source_url=source.url,
            platform="rss",
            title=feed.feed.title,
            content="\n\n".join(entries),
        )
```

2. 在 `pipeline.py` 中注册:

```python
from collectors.rss_collector import RSSCollector

# 在 _setup() 方法中
self.register_collector(RSSCollector())
```

3. 在任务中使用:

```yaml
sources:
  - url: https://example.com/feed.xml
    platform: rss
```

---

## 🎨 实际应用场景

### 场景 1: 设计师 - 竞品设计分析

```yaml
task_id: ui-research
name: 移动应用 UI 设计研究
analyzer: design_strategy
keywords: [移动UI, 导航设计, 交互模式]
sources:
  - url: https://mobbin.com/browse/ios/apps
    platform: jina
  - url: https://www.mobile-patterns.com/
    platform: jina
```

**输出**: 设计策略报告，包含市场趋势、设计机会点、具体建议

### 场景 2: 产品经理 - 市场调研

```yaml
task_id: market-research
name: SaaS 产品定价策略研究
analyzer: semantic
keywords: [定价, SaaS, 订阅模式]
sources:
  - url: https://competitor1.com/pricing
    platform: web
    css_selectors:
      plans: ".pricing-plan::text"
      prices: ".price::text"
  - url: https://competitor2.com/pricing
    platform: jina
```

**输出**: 语义分析报告，提取定价模式、共同点、差异点

### 场景 3: 研究人员 - 技术调研

```yaml
task_id: tech-research
name: AI Agent 框架技术调研
analyzer: semantic
keywords: [AI Agent, LangChain, AutoGPT]
sources:
  - url: https://github.com/langchain-ai/langchain
    platform: jina
  - url: https://github.com/Significant-Gravitas/AutoGPT
    platform: jina
```

---

## 🐛 常见问题

### Q1: 安装依赖失败？

```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: API Key 未设置？

**错误**: `No module named 'anthropic'` 或 API 调用失败

**解决**:
```bash
export ANTHROPIC_API_KEY="your-key"
python main.py tasks/example.yaml
```

### Q3: 采集失败？

**可能原因**:
- URL 无法访问
- 网站有反爬机制
- CSS 选择器不正确

**解决**:
1. 尝试切换 `platform: jina`（最简单）
2. 使用 `platform: web` + 正确的 CSS 选择器
3. 检查网络连接

### Q4: 如何查看缓存？

```bash
# 查看缓存文件
ls -la .cache/

# 清除缓存
rm -rf .cache/

# 或使用 --no-cache 参数
python main.py tasks/example.yaml --no-cache
```

---

## 📚 文档导航

| 文档 | 用途 |
|------|------|
| `README.md` | 项目概览和功能特性 |
| `QUICKSTART.md` | 快速上手指南 |
| `PRD.md` | 产品需求和技术架构 |
| `PROJECT_STRUCTURE.md` | 详细的项目结构 |
| `PROJECT_COMPLETE.md` | 项目完成报告 |
| `DEMO.md` | 本文档 - 使用演示 |

---

## ✅ 验证安装

运行验证脚本检查项目完整性：

```bash
python verify_project.py
```

**预期输出**:
```
============================================================
Web Intelligence 项目结构验证
============================================================

1. 检查必需文件...
[OK] 所有必需文件都存在

2. 检查 Python 模块导入...
[OK] 核心模块导入成功

============================================================
验证结果
============================================================
[OK] Python 文件: 21 个
[OK] YAML 配置: 3 个
[OK] 文档文件: 6 个
[OK] 总计: 32 个文件

============================================================
[SUCCESS] 项目结构验证通过！
============================================================
```

---

## 🎉 开始使用

1. **安装依赖**: `pip install -r requirements.txt`
2. **配置 API**: `export ANTHROPIC_API_KEY="your-key"`
3. **运行示例**: `python main.py tasks/example.yaml`
4. **查看报告**: `cat output/*.md`
5. **创建任务**: 复制 `tasks/example.yaml` 并修改

---

## 💡 提示

- 使用 `platform: jina` 最简单，无需配置
- 使用 `platform: web` 可精准提取，需要 CSS 选择器
- 使用 `analyzer: semantic` 进行信息分析
- 使用 `analyzer: design_strategy` 生成设计策略
- 缓存默认开启，避免重复采集
- 并发数可通过 `max_concurrent` 调整

---

**项目已就绪，开始您的信息采集与分析之旅！** 🚀
