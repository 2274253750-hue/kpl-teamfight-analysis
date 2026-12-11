"""Small, synchronous adapter for the OpenAI-compatible local HTTP API."""

from __future__ import annotations

import http.client
import json
import math
from urllib.parse import urlsplit
from uuid import uuid4


class ModelError(RuntimeError):
    """The configured model server could not complete a request."""


class OpenAIProvider:
    def __init__(
        self,
        base_url: str,
        model: str,
        *,
        api_key: str | None = None,
        timeout: float = 120,
    ):
        try:
            url = urlsplit(base_url.strip())
            self._port = url.port
            self._host = url.hostname
        except ValueError:
            raise ModelError("模型服务地址格式有误，请检查主机和端口。") from None
        if url.scheme not in {"http", "https"} or not self._host:
            raise ModelError("模型服务地址需要包含 http:// 或 https:// 和主机名。")
        if url.username is not None or url.password is not None or url.query or url.fragment:
            raise ModelError("模型服务地址请只填写 API 根地址，认证密钥需单独配置。")
        if (
            not isinstance(timeout, (float, int))
            or isinstance(timeout, bool)
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ModelError("模型请求超时需要设置为大于零的有限秒数。")
        self._connection = (
            http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
        )
        self._prefix = url.path.rstrip("/") or "/v1"
        self.model = model
        self._api_key = api_key
        self._timeout = timeout

    def _request(self, route: str, payload: dict | None = None) -> dict:
        headers = {"Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        body = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")

        # http.client connects directly to the selected host. It neither reads
        # proxy environment variables nor follows redirects with user content.
        conn = self._connection(self._host, self._port, timeout=self._timeout)
        try:
            conn.request("POST" if body is not None else "GET", f"{self._prefix}/{route}", body, headers)
            response = conn.getresponse()
            if not 200 <= response.status < 300:
                hints = {
                    400: "检查模型名、上下文长度及模型对所启用工具的支持。",
                    401: "检查模型服务的认证密钥。",
                    403: "检查认证密钥及模型访问权限。",
                    404: "检查 API 根地址和已加载的模型名。",
                    413: "输入过大，请缩短对话。",
                    422: "检查请求参数及模型是否支持所启用的工具。",
                    429: "服务繁忙，请稍后重试。",
                }
                hint = hints.get(response.status, "请查看模型服务日志。")
                if 300 <= response.status < 400:
                    hint = "请直接配置跳转后的 API 根地址。"
                # Some backends echo the entire request in their error bodies.
                raise ModelError(f"模型服务 {route} 返回 HTTP {response.status}。{hint}")
            data = json.loads(response.read().decode("utf-8"))
        except TimeoutError:
            raise ModelError("模型服务响应超时，请检查服务状态或增加超时设置。") from None
        except (OSError, http.client.HTTPException):
            raise ModelError("无法与模型服务通信，请检查服务是否运行、地址、端口及 HTTPS 配置。") from None
        except (UnicodeError, ValueError):
            raise ModelError("模型请求格式或服务响应有误，请检查 API 根地址、认证配置及 JSON 支持。") from None
        finally:
            conn.close()
        if not isinstance(data, dict):
            raise ModelError("模型服务应返回 JSON 对象，请检查 API 根地址。")
        return data

    def list_models(self) -> list[str]:
        models = self._request("models").get("data")
        if not isinstance(models, list):
            raise ModelError("模型列表缺少 data 数组，请检查 /models 接口。")
        names: list[str] = []
        for entry in models:
            name = entry.get("id") if isinstance(entry, dict) else None
            if not isinstance(name, str) or not name.strip():
                raise ModelError("模型列表中存在缺少有效 id 的条目。")
            names.append(name)
        return names

    def complete(self, messages: list[dict], tools: list[dict]) -> dict:
        if not self.model or not self.model.strip():
            raise ModelError("请先配置模型名，可通过 models 命令查看服务返回的 id。")
        payload = {"model": self.model, "messages": messages, "stream": False}
        if tools:
            payload["tools"] = tools
        choices = self._request("chat/completions", payload).get("choices")
        if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
            raise ModelError("对话响应缺少有效的 choices，请检查模型服务的 Chat Completions 接口。")
        choice = choices[0]
        if choice.get("finish_reason") == "length":
            raise ModelError("模型输出达到长度上限，请调整服务的输出上限或缩短输入后重试。")
        message = choice.get("message")
        if not isinstance(message, dict) or message.get("role") != "assistant":
            raise ModelError("对话响应缺少 assistant 消息。")
        content = message.get("content")
        if content is not None and not isinstance(content, str):
            raise ModelError("模型消息的 content 应为文本或 null。")
        result = {"role": "assistant", "content": content}
        reasoning = message.get("reasoning_content")
        if isinstance(reasoning, str):
            result["reasoning_content"] = reasoning
        calls = message.get("tool_calls")
        if calls is not None and not isinstance(calls, list):
            raise ModelError("模型消息的 tool_calls 应为数组。")
        if calls:
            result["tool_calls"] = _tool_calls(calls)
        elif not content:
            raise ModelError("模型返回了空消息，请检查模型的对话模板和输出限制。")
        return result


def _tool_calls(calls: list) -> list[dict]:
    normalized = []
    ids = set()
    for call in calls:
        if not isinstance(call, dict) or call.get("type", "function") != "function":
            raise ModelError("模型返回了不受支持的工具调用类型。")
        function = call.get("function")
        name = function.get("name") if isinstance(function, dict) else None
        if not isinstance(name, str) or not name.strip():
            raise ModelError("模型工具调用缺少函数名。")
        arguments = function.get("arguments")
        if isinstance(arguments, dict):
            arguments = json.dumps(arguments, ensure_ascii=False)
        if not isinstance(arguments, str):
            raise ModelError("模型工具调用缺少有效的 arguments。")
        # Some local templates omit the correlation id. It must be present on
        # both the assistant call and the tool reply sent in the next request.
        call_id = call.get("id")
        if call_id is None or call_id == "":
            call_id = f"call_{uuid4().hex}"
        if not isinstance(call_id, str) or not call_id.strip() or call_id in ids:
            raise ModelError("模型工具调用的 id 无效或重复。")
        ids.add(call_id)
        normalized.append({
            "id": call_id,
            "type": "function",
            "function": {"name": name, "arguments": arguments},
        })
    return normalized
