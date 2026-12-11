import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from local_harness.provider import ModelError, OpenAIProvider


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.responses = []
        requests, responses = self.requests, self.responses

        class Handler(BaseHTTPRequestHandler):
            def handle_request(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                requests.append((self.path, self.headers.get("Authorization"), json.loads(body) if body else None))
                status, payload = responses.pop(0)
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                if status == 307:
                    self.send_header("Location", "/redirected")
                self.end_headers()
                self.wfile.write(json.dumps(payload).encode())

            do_GET = do_POST = handle_request

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.provider = OpenAIProvider(f"http://127.0.0.1:{server.server_port}/local/v1/", "local", api_key="test-key")

    def test_models_and_plain_chat(self):
        self.responses.extend([
            (200, {"data": [{"id": "local"}]}),
            (200, {"choices": [{"message": {"role": "assistant", "content": "你好"}}]}),
        ])
        self.assertEqual(self.provider.list_models(), ["local"])
        messages = [{"role": "user", "content": "你好"}]
        self.assertEqual(self.provider.complete(messages, [])["content"], "你好")
        self.assertEqual(self.requests, [
            ("/local/v1/models", "Bearer test-key", None),
            ("/local/v1/chat/completions", "Bearer test-key", {"model": "local", "messages": messages, "stream": False}),
        ])

    def test_normalizes_local_tool_calls(self):
        message = {
            "role": "assistant", "reasoning_content": "inspect", "content": None,
            "tool_calls": [
                {"function": {"name": "inspect", "arguments": {"value": "你好"}}},
                {"id": "keep-me", "type": "function", "function": {"name": "inspect", "arguments": "{}"}},
            ],
        }
        self.responses.append((200, {"choices": [{"message": message}]}))
        tools = [{"type": "function", "function": {"name": "inspect", "parameters": {"type": "object"}}}]
        result = self.provider.complete([], tools)
        self.assertEqual(self.requests[-1][2]["tools"], tools)
        first, second = result["tool_calls"]
        self.assertTrue(first["id"])
        self.assertEqual(json.loads(first["function"]["arguments"]), {"value": "你好"})
        self.assertEqual(second["id"], "keep-me")
        self.assertEqual(result["reasoning_content"], "inspect")

    def test_redirect_is_not_followed_and_error_body_is_private(self):
        self.responses.append((307, {"error": {"message": "test-key"}}))
        with self.assertRaisesRegex(ModelError, "HTTP 307") as error:
            self.provider.list_models()
        self.assertNotIn("test-key", str(error.exception))
        self.assertEqual(len(self.requests), 1)

    def test_malformed_success(self):
        self.responses.append((200, {"choices": []}))
        with self.assertRaisesRegex(ModelError, "choices"):
            self.provider.complete([], [])
