# 主流 LLM 厂商 API 请求/响应格式对照

本文用同一段对话（system: `You are a helpful assistant.`，user: `hi`，输出上限 100 token）对比各家 API 的原始 JSON 结构。

---

## 1. OpenAI 兼容格式

适用：OpenAI、DeepSeek、Kimi、GLM、Qwen、Doubao、MiniMax、vLLM、Ollama、LiteLLM、OpenRouter。

**请求**：`POST {base_url}/chat/completions`

```json
{
  "model": "gpt-4o",
  "messages": [
    { "role": "system", "content": "You are a helpful assistant." },
    { "role": "user", "content": "hi" }
  ],
  "max_tokens": 100,
  "temperature": 0.7
}
```

**响应**

```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1733241600,
  "model": "gpt-4o-2024-08-06",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 18, "completion_tokens": 9, "total_tokens": 27 }
}
```

**特征**

- system 提示作为 `messages` 数组的第一条。
- `max_tokens` 可选。
- 模型名在请求体中。
- 认证：`Authorization: Bearer {api_key}`。

---

## 2. Anthropic

**请求**：`POST https://api.anthropic.com/v1/messages`

```json
{
  "model": "claude-haiku-4-5",
  "max_tokens": 100,
  "system": "You are a helpful assistant.",
  "messages": [{ "role": "user", "content": "hi" }]
}
```

**响应**

```json
{
  "id": "msg_01XFDUDYJgAACzvnptvVoYEL",
  "type": "message",
  "role": "assistant",
  "model": "claude-haiku-4-5",
  "content": [{ "type": "text", "text": "Hello! How can I help you today?" }],
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": { "input_tokens": 18, "output_tokens": 9 }
}
```

**特征**

- `system` 是**顶层字段**，不放在 `messages` 里（类型为 `Union[str, TextBlockParam]`）。
- `max_tokens` **必填**（SDK 中定义为 `Required[int]`）。
- `content` 是 **content block 数组**，文本要写成 `{"type": "text", "text": "..."}`。
- 认证：`Authorization: Bearer ...` + `anthropic-version: 2023-06-01`。
- 结束原因为 `stop_reason`，token 计数为 `input_tokens` / `output_tokens`。

---

## 3. Google Gemini

**请求**：`POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`

```json
{
  "system_instruction": {
    "parts": [{ "text": "You are a helpful assistant." }]
  },
  "contents": [{ "role": "user", "parts": [{ "text": "hi" }] }],
  "generationConfig": {
    "maxOutputTokens": 100,
    "temperature": 0.7
  }
}
```

**响应**

```json
{
  "candidates": [
    {
      "content": {
        "role": "model",
        "parts": [{ "text": "Hello! How can I help you today?" }]
      },
      "finishReason": "STOP"
    }
  ],
  "usageMetadata": {
    "promptTokenCount": 18,
    "candidatesTokenCount": 9,
    "totalTokenCount": 27
  }
}
```

**特征**

- **模型名在 URL 路径里**，不在请求体中。
- 对话字段是 `contents`，不是 `messages`。
- 消息内容用 `parts` 数组。
- assistant 角色是 `"model"`，不是 `"assistant"`。
- 生成参数集中在 `generationConfig` 下，输出上限叫 `maxOutputTokens`。
- 认证：`x-goog-api-key` 请求头（或 URL 参数 `?key=`）。
- `finishReason` 为大写枚举（`STOP`、`MAX_TOKENS`、`SAFETY` 等）。

---

## 4. 流式响应差异

**OpenAI 兼容**

```
data: {"choices":[{"delta":{"content":"Hello"}}]}
data: {"choices":[{"delta":{"content":"!"}}]}
data: [DONE]
```

**Anthropic**

```
event: message_start
data: {"type":"message_start","message":{...}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Hello"}}

event: message_stop
data: {"type":"message_stop"}
```

**Gemini**

```
[{"candidates":[{"content":{"parts":[{"text":"Hello"}]}}]}]
[{"candidates":[{"content":{"parts":[{"text":"!"}]}}]}]
```

---

## 5. 参数名对照总表

| 维度             | OpenAI 兼容                       | Anthropic                                     | Gemini                               |
| :--------------- | :-------------------------------- | :-------------------------------------------- | :----------------------------------- |
| 端点             | `/chat/completions`               | `/v1/messages`                                | `/{model}:generateContent`           |
| 认证头           | `Authorization: Bearer`           | `Authorization: Bearer` + `anthropic-version` | `x-goog-api-key`                     |
| 模型名位置       | 请求体                            | 请求体                                        | URL 路径                             |
| 对话字段         | `messages`                        | `messages`                                    | `contents`                           |
| system 提示      | `messages[0]`                     | 顶层 `system`                                 | `system_instruction`                 |
| 单条内容         | `content: "str"`                  | `content: [{type:"text"}]`                    | `parts: [{text}]`                    |
| assistant 角色名 | `"assistant"`                     | `"assistant"`                                 | `"model"`                            |
| 输出上限         | `max_tokens`（可选）              | `max_tokens`（**必填**）                      | `generationConfig.maxOutputTokens`   |
| 温度             | `temperature`                     | `temperature`                                 | `generationConfig.temperature`       |
| 结束原因         | `finish_reason: "stop"`           | `stop_reason: "end_turn"`                     | `finishReason: "STOP"`               |
| 工具调用         | `tool_calls` / `arguments` 字符串 | `tool_use` block / `input` 对象               | `functionCall` / `args` 对象         |
| 输入 token       | `usage.prompt_tokens`             | `usage.input_tokens`                          | `usageMetadata.promptTokenCount`     |
| 输出 token       | `usage.completion_tokens`         | `usage.output_tokens`                         | `usageMetadata.candidatesTokenCount` |
| 流式格式         | `data:` SSE + `[DONE]`            | 命名事件 SSE                                  | JSON 数组流                          |
| 结构化输出       | `response_format`                 | 依赖工具调用方案                              | `generationConfig.responseSchema`    |

---

## 6. 厂商兼容性清单

### 完全兼容 OpenAI 格式（换 `base_url` + 模型名即可）

| 厂商                          | base_url 示例                                       |
| :---------------------------- | :-------------------------------------------------- |
| OpenAI                        | `https://api.openai.com/v1`                         |
| DeepSeek                      | `https://api.deepseek.com/v1`                       |
| Kimi                          | `https://api.moonshot.cn/v1`                        |
| GLM                           | `https://open.bigmodel.cn/api/paas/v4`              |
| Qwen                          | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 火山方舟                      | `https://ark.cn-beijing.volces.com/api/v3`          |
| MiniMax                       | `https://api.minimax.chat/v1`                       |
| 本地 vLLM                     | `http://localhost:8000/v1`                          |
| 本地 Ollama                   | `http://localhost:11434/v1`                         |
| LiteLLM / OpenRouter / OneAPI | 网关地址                                            |

### 通过兼容层支持

| 厂商          | base_url                                                   |
| :------------ | :--------------------------------------------------------- |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` |

### 不提供 OpenAI 兼容端点

| 厂商      | 说明                                                                       |
| :-------- | :------------------------------------------------------------------------- |
| Anthropic | 只能通过 LiteLLM / OpenRouter / OneAPI 等网关转换，或使用 `AnthropicModel` |

---

## 7. 在 pydantic-ai 中如何选型

| 目标                | 模型类            | Provider 类         | base_url           |
| :------------------ | :---------------- | :------------------ | :----------------- |
| 公司 LiteLLM 网关   | `OpenAIChatModel` | `OpenAIProvider`    | 网关地址           |
| DeepSeek / 国产厂商 | `OpenAIChatModel` | `OpenAIProvider`    | 厂商 `/v1`         |
| 本地 vLLM / Ollama  | `OpenAIChatModel` | `OpenAIProvider`    | 本地地址           |
| OpenAI 官方         | `OpenAIChatModel` | `OpenAIProvider`    | 可省略（默认官方） |
| Anthropic 官方      | `AnthropicModel`  | `AnthropicProvider` | 可省略（默认官方） |
| Gemini 官方         | `GoogleModel`     | `GoogleProvider`    | 可省略（默认官方） |

```python
# OpenAI 兼容（含 DeepSeek、网关、本地模型）
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

model = OpenAIChatModel(
    model_name=os.environ["LLM_MODEL_ID"],
    provider=OpenAIProvider(
        base_url=os.environ["LLM_BASE_URL"],
        api_key=os.environ["LLM_API_KEY"],
    ),
)
```

```python
# Anthropic
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.anthropic import AnthropicProvider

model = AnthropicModel(
    model_name=os.environ["ANTHROPIC_MODEL_ID"],
    provider=AnthropicProvider(
        base_url=os.environ["ANTHROPIC_BASE_URL"],
        api_key=os.environ["ANTHROPIC_API_KEY"],
    ),
)
```

```python
# Gemini
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider

model = GoogleModel(
    model_name=os.environ["GEMINI_MODEL_ID"],
    provider=GoogleProvider(
        base_url=os.environ["GEMINI_BASE_URL"],
        api_key=os.environ["GEMINI_API_KEY"],
    ),
)
```

## 8. 系统代理

```zsh
proxy_on() {
  export http_proxy=http://127.0.0.1:7897
  export https_proxy=http://127.0.0.1:7897
  export all_proxy=socks5://127.0.0.1:7897
  export HTTP_PROXY=$http_proxy HTTPS_PROXY=$https_proxy ALL_PROXY=$all_proxy
  export no_proxy="localhost,127.0.0.1,192.168.0.0/16"
  echo "Proxy ON!"
}

proxy_off() {
  unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY no_proxy NO_PROXY
  echo "Proxy OFF!"
}
```

---

## 参考资料

- [OpenAI Chat Completions API](https://platform.openai.com/docs/api-reference/chat)
- [Anthropic Messages API](https://platform.claude.com/docs/en/api/messages)
- [Gemini generateContent API](https://ai.google.dev/api/generate-content)
- [Gemini OpenAI API](https://ai.google.dev/gemini-api/docs/openai)
- [Pydantic AI Models](https://ai.pydantic.dev/models/)
