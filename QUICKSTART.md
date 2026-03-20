# 快速开始指南

## 安装步骤

### 1. 克隆或创建项目

```bash
cd D:/project/agent/design-evaluation
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 Playwright（如需使用 Scrapling 的浏览器模式）

```bash
playwright install chromium
```

### 5. 配置环境变量

```bash
# Linux/Mac
export ANTHROPIC_API_KEY="your-api-key-here"

# Windows
set ANTHROPIC_API_KEY=your-api-key-here
```

或创建 `.env` 文件：

```bash
ANTHROPIC_API_KEY=your-api-key-here
```

---

## 运行示例

### 示例 1：基础语义分析

```bash
python main.py tasks/example.yaml
```

### 示例 2：创建自定义任务

创建 `tasks/my-task.yaml`：

```yaml
task_id: my-task-001
name: 我的分析任务
description: 分析特定主题的网页内容
keywords:
  - 关键词1
  - 关键词2
analyzer: semantic
output_dir: output
max_concurrent: 3

sources:
  - url: https://example.com/page1
    platform: jina
  - url: https://example.com/page2
    platform: jina
```

运行：

```bash
python main.py tasks/my-task.yaml
```

### 示例 3：使用 Scrapling 精准提取

```yaml
sources:
  - url: https://example.com/product
    platform: web
    css_selectors:
      title: "h1.product-title::text"
      price: ".price::text"
      description: ".description p::text"
      features: ".features li::text"
```

### 示例 4：设计策略分析

```yaml
task_id: design-strategy-001
name: 竞品设计策略分析
analyzer: design_strategy  # 使用设计策略分析器
keywords:
  - 用户体验
  - 交互设计
sources:
  - url: https://competitor1.com
    platform: jina
  - url: https://competitor2.com
    platform: jina
```

---

## 命令行选项

```bash
# 基础用法
python main.py <task.yaml>

# 指定配置文件
python main.py tasks/my-task.yaml --config config.yaml

# 禁用缓存（强制重新采集）
python main.py tasks/my-task.yaml --no-cache
```

---

## 输出结果

报告将保存在 `output/` 目录：

```
output/
└── example-001_semantic_20260320_143022.md
```

---

## 常见问题

### Q: 采集失败怎么办？

A: 检查以下几点：
1. URL 是否可访问
2. 网络连接是否正常
3. 是否需要使用 `platform: web` 而不是 `jina`
4. 查看错误信息，可能需要添加 CSS 选择器

### Q: LLM 分析失败？

A: 检查：
1. `ANTHROPIC_API_KEY` 是否正确设置
2. API 配额是否充足
3. 网络是否能访问 Anthropic API

### Q: 如何添加新的数据源？

A: 参考 `collectors/` 目录下的示例，创建新的 Collector 类。

### Q: 缓存在哪里？

A: 缓存文件在 `.cache/` 目录，可以手动删除或使用 `--no-cache` 选项。

---

## 下一步

- 查看 [README.md](README.md) 了解完整功能
- 查看 [PRD.md](PRD.md) 了解项目规划
- 修改 `config.yaml` 自定义配置
- 创建自己的任务配置文件
