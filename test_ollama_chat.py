import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ollama_chat import chat, models, request_json


class MockOllama(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, value):
        raw = json.dumps(value).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/tags":
            self.send_json({"models": [{"name": "test:model"}]})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if payload.get("model") != "test:model" or payload.get("stream") is not False:
            self.send_error(400)
            return
        self.send_json({"message": {"content": payload["messages"][0]["content"]}})


class OllamaTests(unittest.TestCase):
    def setUp(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), MockOllama)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def test_list(self):
        self.assertEqual(models(base=self.base), ["test:model"])

    def test_chat_with_unicode(self):
        self.assertEqual(chat("test:model", "বাংলা", base=self.base), "বাংলা")

    def test_failed_request(self):
        with self.assertRaisesRegex(RuntimeError, "HTTP 404"):
            request_json("/missing", base=self.base)


if __name__ == "__main__":
    unittest.main()
