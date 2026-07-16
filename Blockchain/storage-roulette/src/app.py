import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


HOST = "0.0.0.0"
PORT = 5000
CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

SOURCE = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Roulette {
    uint256 public spinCount;
    bytes32 private secretFlag;

    constructor(bytes32 _secretFlag) {
        secretFlag = _secretFlag;
    }

    function spin(uint256 guess) external returns (bool) {
        spinCount++;
        return guess == uint256(secretFlag);
    }
}
"""


def padded_hex_flag() -> str:
    raw = os.environ.get("GZCTF_FLAG", "HIB{storage_roulette_local}").encode()
    return "0x" + raw.hex().ljust(64, "0")


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, status: int = 200, content_type: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/":
            body = f"""
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>storage-roulette</title></head>
<body>
  <h1>storage-roulette</h1>
  <p>RPC endpoint: <code>POST /rpc</code></p>
  <p>Contract address: <code>{CONTRACT_ADDRESS}</code></p>
  <p>Source: <a href="/source">/source</a></p>
</body>
</html>
""".encode()
            self._send(body, content_type="text/html; charset=utf-8")
            return

        if self.path == "/source":
            self._send(SOURCE.encode(), content_type="text/plain; charset=utf-8")
            return

        self._send(b"not found", status=404, content_type="text/plain; charset=utf-8")

    def do_POST(self) -> None:
        if self.path != "/rpc":
            self._send(b"not found", status=404, content_type="text/plain; charset=utf-8")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)

        try:
            request = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            self._send(b'{"jsonrpc":"2.0","error":{"code":-32700,"message":"parse error"},"id":null}')
            return

        method = request.get("method")
        params = request.get("params", [])
        result = None

        if method == "web3_clientVersion":
            result = "HIB-RPC/1.0"
        elif method == "eth_chainId":
            result = hex(31337)
        elif method == "eth_getStorageAt":
            address = params[0].lower() if len(params) > 0 else ""
            slot = params[1] if len(params) > 1 else ""
            if address == CONTRACT_ADDRESS.lower() and slot in ("0x1", "1"):
                result = padded_hex_flag()
            else:
                result = "0x" + ("00" * 32)
        else:
            response = {
                "jsonrpc": "2.0",
                "error": {"code": -32601, "message": "method not found"},
                "id": request.get("id"),
            }
            self._send(json.dumps(response).encode())
            return

        response = {"jsonrpc": "2.0", "result": result, "id": request.get("id")}
        self._send(json.dumps(response).encode())


if __name__ == "__main__":
    HTTPServer((HOST, PORT), Handler).serve_forever()
