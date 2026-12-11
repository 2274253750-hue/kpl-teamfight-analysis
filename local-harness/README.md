# Local Harness

一个连接本地模型服务的 Python agent harness。可以单次提问、在终端连续对话，或在自己的程序中调用 `Session.ask()`。默认连接本机 Ollama，会话只保存在内存中，启动时的工具列表为空。运行时只用 Python 标准库。

模型适配器、会话循环和工具注册表各自独立。这一设计借鉴了 [DeepSeek Harness 的架构](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/architecture.md)。本项目的可执行插件使用 Python 注册接口，移植上游 Cordis 插件时需要适配。

## 第一次运行

准备 Python 3.11 或更高版本，并启动已经部署好模型的服务。在本文件所在的项目目录打开终端，先查看服务实际返回的模型 ID。

```powershell
python -m local_harness models
```

下面使用本机已验证的模型 ID。换机器时，把 `--model` 的值换成上一步列出的 ID。服务只列出一个模型时可以省略 `--model`。

```powershell
python -m local_harness chat --model qwen3-vl:4b-instruct-q4_K_M
python -m local_harness run --model qwen3-vl:4b-instruct-q4_K_M "用一句话说明什么是上下文窗口。"
```

`chat` 中输入 `/reset` 可清空对话并保留已启用的 skill，`/exit` 退出。单次运行用 `run`，提示词为 `-` 时读取标准输入全文，便于管道输入多行文本。回答写入标准输出，诊断信息写入标准错误。Windows 上对接 UTF-8 管道时可用 `python -X utf8 -m local_harness` 启动。

## 连接其他模型服务

适配器调用 OpenAI 兼容的 `GET /v1/models` 和 `POST /v1/chat/completions`。显式指定模型 ID 时，对话可直接使用后一个接口。以下地址是本机部署示例，端口和服务前缀可以覆盖。

| 模型服务 | API 根地址示例 |
| --- | --- |
| [Ollama](https://docs.ollama.com/api/openai-compatibility) | `http://127.0.0.1:11434/v1`（默认） |
| [LM Studio](https://lmstudio.ai/docs/developer/openai-compat) | `http://127.0.0.1:1234/v1` |
| [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) | `http://127.0.0.1:8080/v1` |
| [vLLM](https://docs.vllm.ai/en/stable/serving/online_serving/) | `http://127.0.0.1:8000/v1` |

```powershell
python -m local_harness models --base-url http://127.0.0.1:1234/v1
python -m local_harness chat --base-url http://127.0.0.1:1234/v1 --model "你的模型ID"
```

要保存常用配置，将 [harness.example.toml](harness.example.toml) 复制为 `harness.toml`，设置 `base_url` 和 `model`，再运行 `python -m local_harness chat --config harness.toml`。命令行中显式给出的地址和模型优先。需要 Bearer 认证时，在配置的 `api_key_env` 中填写存放密钥的环境变量名。

## 添加 skill

将工作方法写入一个目录的 `SKILL.md`。运行时显式选择文件或目录，正文就会追加到本次会话的系统提示中。支持 UTF-8 Markdown 和可选 YAML 文件头。下面会启用随附的[摘要 skill](examples/skills/summary/SKILL.md)。

```powershell
python -m local_harness run --model qwen3-vl:4b-instruct-q4_K_M --skill examples/skills/summary "请总结：周一测试了10个样本，9个通过，第10个仍在复查。"
```

可重复使用 `--skill`，也可以在配置中写 `skills = ["examples/skills/summary"]`。系统提示按配置中的 skill、命令行 skill 的顺序拼接。配置文件里的相对路径以配置所在目录为准，命令行路径以当前工作目录为准。

## 添加工具插件

Python 文件导出 `register(registry)`，在其中调用 `registry.add_tool(name, description, parameters, handler)`。参数声明使用对象类型的 JSON Schema，模型给出的参数按关键字传给 handler。插件负责校验具体取值。handler 可以返回字符串，也可以返回能序列化为 JSON 的对象。已启用的插件在当前 Python 进程中执行，请选择可信文件。

下面的命令启用[文本统计插件](examples/plugins/text_stats.py)。`--show-tools` 会在实际分派工具时向标准错误写入 `[tool] text_stats`，可用来核对模型是否调用了插件。这个例子应得到 6 个字符、1 行。

```powershell
python -m local_harness run --model qwen3-vl:4b-instruct-q4_K_M --plugin examples/plugins/text_stats.py --show-tools "请调用 text_stats 统计字符串 abcXYZ 的字符数和行数。"
```

可重复使用 `--plugin`，或在配置中填写 `plugins = ["examples/plugins/text_stats.py"]`。模型和服务的对话模板都需要支持原生工具调用。普通文本模型可以使用对话和 Markdown skill。

每轮提问默认最多执行 6 批工具调用。同批结果按调用 ID 回传给模型，由模型生成最终回答。可用 `max_tool_rounds` 调整上限，设为 0 时只启用文本对话与 skill。失败轮次会丢弃本轮对话草稿，插件已经产生的外部副作用仍然有效。

## 从 Python 调用

```python
from local_harness import OpenAIProvider, Registry, Session

provider = OpenAIProvider("http://127.0.0.1:11434/v1", "qwen3-vl:4b-instruct-q4_K_M")
session = Session(provider, Registry())
print(session.ask("记住本次试验的编号 A17。"))
print(session.ask("刚才的编号是什么？"))
```

接入其他协议时，实现 `ModelProvider.complete(messages, tools)` 并传给 `Session`。输入是对话消息列表和已启用的工具声明，返回一条 `role="assistant"` 的消息，含文本或原生 `tool_calls`。内置 HTTP 适配器使用非流式请求。对话采用完整历史，超过服务的上下文窗口时可用 `/reset` 开始新会话。

## 验证

在项目根目录运行测试。测试使用临时目录、脚本化模型响应及本机回环 HTTP 服务，无需下载模型。

```powershell
python -m unittest discover -s tests -v
```
