"""Run against a local Unity MCP server with python Tests~/test_initialized.py [port]."""

import json
import sys
import unittest
from http.client import HTTPConnection


PORT = int(sys.argv.pop(1)) if __name__ == "__main__" and len(sys.argv) > 1 else 8080


def post(method, **fields):
    connection = HTTPConnection("127.0.0.1", PORT, timeout=5)
    try:
        connection.request(
            "POST", "/", json.dumps({"jsonrpc": "2.0", "method": method, **fields}),
            {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        )
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


class InitializedTests(unittest.TestCase):
    def test_handshake(self):
        status, body = post("initialize", id="init-test", params={
            "protocolVersion": "2025-03-26",
            "clientInfo": {"name": "handshake-test", "version": "1"},
            "capabilities": {},
        })
        self.assertEqual(status, 200)
        self.assertIn("result", json.loads(body))
        self.assertEqual(post("notifications/initialized"), (202, b""))
        self.assertEqual(post("notifications/initialized", params={}), (202, b""))

    def test_request_with_id_still_gets_a_response(self):
        status, body = post("notifications/initialized", id="request-test")
        self.assertEqual(status, 200)
        message = json.loads(body)
        self.assertEqual(message["id"], "request-test")
        self.assertEqual(message["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
