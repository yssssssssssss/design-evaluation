# FastAPI Web 使用说明

## 启动方式

先安装依赖：

```bash
pip install -r requirements.txt
```

再启动 Web 服务：

```bash
uvicorn app:app --reload
```

启动后访问：

```text
http://127.0.0.1:8000
```

## 页面说明

- `/`：新建分析任务
- `/reports`：历史报告列表
- `/reports/{filename}`：报告详情页
- `/latest`：跳转到最新报告
- `/healthz`：健康检查

## 输入规则

- URL：每行一个
- 关键词：每行一个
- 当前网页提交默认使用 `jina` 采集器

## 说明

- Web 端不会替代原有 CLI，用法仍然保留
- 生成的报告仍然保存在 `output/` 目录
- 当前实现为同步执行页面，分析时间较长时需要等待请求完成
