# PRD - Web Intelligence 网页信息采集与分析系统

## 1. 项目概述

### 1.1 项目背景
在设计评估和竞品分析场景中，需要从多个网页来源采集信息，并通过 LLM 进行智能分析，生成结构化的分析报告。现有工具分散且缺乏统一的工作流，需要一个可扩展的自动化系统。

### 1.2 项目目标
构建一个基于 **Scrapling** 和 **Agent-Reach** 的可扩展信息采集与分析框架，支持：
- 从多种来源（网页、社交媒体等）采集指定内容
- 基于关键词过滤和提取信息
- 通过 LLM 进行语义分析和策略生成
- 输出结构化的分析报告

### 1.3 核心价值
- **自动化** - 减少手动采集和整理的时间成本
- **智能化** - LLM 深度分析，提取洞察
- **可扩展** - 插件化架构，易于添加新的数据源和分析器
- **标准化** - 统一的配置和输出格式

---

## 2. 用户画像

### 2.1 目标用户
- **设计师** - 需要分析竞品设计趋势
- **产品经理** - 需要市场调研和竞品分析
- **研究人员** - 需要从多个来源收集和分析信息
- **开发者** - 需要自动化信息采集工作流

### 2.2 使用场景
1. **竞品设计分析** - 采集多个竞品网站的设计信息，分析设计趋势
2. **市场调研** - 从新闻、博客、社交媒体采集行业动态
3. **用户研究** - 收集用户反馈和评论，进行情感分析
4. **技术调研** - 采集技术文档和最佳实践

---

## 3. 功能需求

### 3.1 首期功能（Phase 1）

#### 3.1.1 数据采集层
**优先级：P0**

| 功能 | 描述 | 实现方式 |
|------|------|---------|
| 网页采集 | 采集普通网页内容 | Scrapling |
| Jina Reader | 快速转换网页为 Markdown | Jina API |
| CSS 选择器 | 精准提取指定字段 | Scrapling CSS |
| 关键词过滤 | 根据关键词筛选内容 | 文本匹配 |
| 并发采集 | 同时采集多个来源 | asyncio |
| 缓存机制 | 避免重复采集 | 文件缓存 |

**验收标准：**
- 支持至少 3 种采集方式（Jina、Web、Social）
- 并发采集 5+ 个 URL，耗时 < 30s
- 缓存命中率 > 80%

#### 3.1.2 语义分析
**优先级：P0**

| 功能 | 描述 |
|------|------|
| 主题提取 | 识别核心主题和子主题 |
| 信息摘要 | 每个来源的核心观点总结 |
| 跨源关联 | 分析不同来源的关联性 |
| 关键词网络 | 构建关键词语义关系 |
| 可信度评估 | 评估信息质量 |

**验收标准：**
- 生成结构化的 Markdown 报告
- 包含 6 个分析维度
- LLM 调用成功率 > 95%

#### 3.1.3 配置与输出
**优先级：P0**

- YAML 格式任务配置
- Markdown 格式报告输出
- 命令行界面

---

### 3.2 二期功能（Phase 2）

#### 3.2.1 设计策略分析器
**优先级：P1**

基于采集的信息，生成设计策略报告：
- 市场洞察
- 用户需求分析
- 竞品设计分析
- 设计机会点
- 具体设计建议
- 优先级排序

#### 3.2.2 扩展数据源
**优先级：P1**

- Twitter 采集（Agent-Reach xreach）
- YouTube 字幕提取（yt-dlp）
- RSS 订阅源
- GitHub 仓库信息

#### 3.2.3 增强功能
**优先级：P2**

- JSON 格式输出
- HTML 报告生成
- 数据可视化
- 定时任务调度
- Web UI 界面

---

## 4. 技术架构

### 4.1 技术栈

| 层级 | 技术选型 | 说明 |
|------|---------|------|
| 采集层 | Scrapling, Jina Reader, Agent-Reach | 多源采集 |
| 分析层 | Claude API (Anthropic) | LLM 分析 |
| 存储层 | 文件系统 | 缓存和输出 |
| 配置层 | YAML | 任务配置 |
| 语言 | Python 3.10+ | 主要开发语言 |

### 4.2 系统架构

```
┌─────────────────────────────────────────┐
│           Task Config (YAML)            │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│            Pipeline 流水线               │
│  ┌─────────────────────────────────┐   │
│  │  1. Collector Registry          │   │
│  │     - JinaCollector             │   │
│  │     - ScraplingCollector        │   │
│  │     - SocialCollector           │   │
│  └─────────────────────────────────┘   │
│  ┌─────────────────────────────────┐   │
│  │  2. Async Collection + Cache    │   │
│  └─────────────────────────────────┘   │
│  ┌─────────────────────────────────┐   │
│  │  3. Analyzer Registry           │   │
│  │     - SemanticAnalyzer          │   │
│  │     - DesignStrategyAnalyzer    │   │
│  └─────────────────────────────────┘   │
│  ┌─────────────────────────────────┐   │
│  │  4. Reporter                    │   │
│  │     - MarkdownReporter          │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         Analysis Report (MD)            │
└─────────────────────────────────────────┘
```

### 4.3 扩展机制

**插件化设计：**
1. **Collector** - 继承 `BaseCollector`，实现 `collect()` 方法
2. **Analyzer** - 继承 `BaseAnalyzer`，实现 `analyze()` 方法
3. **Reporter** - 继承 `BaseReporter`，实现 `save()` 方法

**注册机制：**
```python
pipeline.register_collector(MyCollector())
pipeline.register_analyzer(MyAnalyzer(llm))
```

---

## 5. 数据模型

### 5.1 核心模型

```python
# 来源配置
SourceConfig:
  - url: str
  - platform: Platform (jina/web/twitter/youtube)
  - keywords: list[str]
  - css_selectors: dict[str, str]

# 采集结果
CollectedItem:
  - source_url: str
  - platform: str
  - title: str
  - content: str
  - keywords_matched: list[str]
  - collected_at: datetime
  - error: Optional[str]

# 任务配置
TaskConfig:
  - task_id: str
  - name: str
  - sources: list[SourceConfig]
  - keywords: list[str]
  - analyzer: str
  - output_dir: str

# 分析结果
AnalysisResult:
  - task_id: str
  - analyzer_type: str
  - sources_count: int
  - valid_sources: int
  - result: dict
  - raw_report: str
```

---

## 6. 非功能需求

### 6.1 性能要求
- 单个 URL 采集时间 < 10s
- 并发采集 10 个 URL < 30s
- LLM 分析响应时间 < 60s
- 缓存命中时采集时间 < 1s

### 6.2 可靠性
- 采集失败自动重试（最多 3 次）
- 单个来源失败不影响整体流程
- 错误信息详细记录

### 6.3 可扩展性
- 支持添加新的 Collector（< 50 行代码）
- 支持添加新的 Analyzer（< 100 行代码）
- 配置驱动，无需修改核心代码

### 6.4 安全性
- API Key 通过环境变量配置
- 不在日志中输出敏感信息
- 缓存文件权限控制

---

## 7. 项目计划

### 7.1 里程碑

| 阶段 | 时间 | 交付物 |
|------|------|--------|
| Phase 1 | Week 1-2 | 基础采集 + 语义分析 |
| Phase 2 | Week 3-4 | 设计策略 + 扩展数据源 |
| Phase 3 | Week 5-6 | 增强功能 + 优化 |

### 7.2 Phase 1 详细任务

**Week 1:**
- [ ] 项目框架搭建
- [ ] 数据模型定义
- [ ] Jina Collector 实现
- [ ] Scrapling Collector 实现
- [ ] 缓存机制实现

**Week 2:**
- [ ] LLM 抽象层
- [ ] Semantic Analyzer 实现
- [ ] Markdown Reporter 实现
- [ ] Pipeline 流水线
- [ ] CLI 入口
- [ ] 测试和文档

---

## 8. 风险与应对

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| 网站反爬 | 采集失败 | 使用 Scrapling 隐身模式 + 重试 |
| LLM API 限流 | 分析延迟 | 添加重试和降级机制 |
| 内容格式多样 | 提取不准确 | 提供 CSS 选择器自定义 |
| 依赖项冲突 | 安装失败 | 使用虚拟环境 + 锁定版本 |

---

## 9. 成功指标

### 9.1 Phase 1 指标
- 支持 3+ 种数据源
- 采集成功率 > 90%
- 生成完整的语义分析报告
- 用户可通过 YAML 配置任务

### 9.2 Phase 2 指标
- 支持 6+ 种数据源
- 生成设计策略报告
- 插件化架构验证（添加新 Collector < 1h）

---

## 10. 附录

### 10.1 参考项目
- [Scrapling](https://github.com/D4Vinci/Scrapling) - 网页爬虫框架
- [Agent-Reach](https://github.com/Panniantong/Agent-Reach) - AI Agent 工具集

### 10.2 相关文档
- `README.md` - 使用指南
- `config.yaml` - 配置说明
- `tasks/example.yaml` - 任务配置示例
