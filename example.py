#!/usr/bin/env python3
"""Minimal client for the SearchForPart MCP server (read only, no key). Python 3.8+, standard library only.

    python3 example.py "AD-9"          # stock and price for a part number or model name
    python3 example.py --search "air dryer"
"""
import json
import sys
import urllib.request
import uuid

ENDPOINT = "https://searchforpart.com/mcp"


def call(method, params=None, correlation_id=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "X-Correlation-ID": correlation_id or uuid.uuid4().hex[:16]})
    with urllib.request.urlopen(req, timeout=30) as resp:
        reply = json.load(resp)
    if "error" in reply:
        raise RuntimeError(reply["error"])
    return reply["result"]


def tool(name, **arguments):
    result = call("tools/call", {"name": name, "arguments": arguments})
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"])
    return result["structuredContent"]


if __name__ == "__main__":
    call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                        "clientInfo": {"name": "searchforpart-example", "version": "1.0"}})
    if len(sys.argv) > 2 and sys.argv[1] == "--search":
        for item in tool("search_parts", query=sys.argv[2])["items"]:
            print(f"{item['part_number']:14} ${item['price']:>9}  {item['stock']:28} {item['name']}")
    else:
        found = tool("check_real_time_availability", part_number=sys.argv[1] if len(sys.argv) > 1 else "AD-9")
        print(json.dumps(found, indent=2))
