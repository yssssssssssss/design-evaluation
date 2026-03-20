# OpenAI 兼容接口配置说明

## 当前接入方式

项目已支持通过配置文件接入 OpenAI 兼容格式接口。

- 默认配置文件：`config.yaml`
- 本地私有覆盖配置：`config.local.yaml`

程序启动时会先读取 `config.yaml`，再自动合并 `config.local.yaml`。

## 当前端点的兼容方式

你提供的端点：`https://new.xychatai.com/codex/v1`
实测支持 `Responses API`，不支持 `Chat Completions API`。

因此当前配置中使用：

```yaml
llm:
  provider: openai
  base_url: https://new.xychatai.com/codex/v1
  api_style: responses
  model: gpt-5.4-xhigh
  api_key: sk-***
  max_tokens: 8000
```

## 使用方式

保持默认启动方式即可：

```bash
python main.py tasks/example.yaml
```

## 说明

- `config.local.yaml` 已加入 `.gitignore`
- 如需切换模型或地址，只改 `config.local.yaml`
- 如需切换兼容模式，可改 `api_style`
  - `responses`
  - `chat_completions`
  - `auto`
