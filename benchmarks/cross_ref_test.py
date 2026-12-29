#!/usr/bin/env python3
"""Three live lookups that check the answer is clean, structured JSON. Python 3.8+, standard library only.

Each case sends a cross-reference or part number and expects the part number the store sells it under.
Prices and stock change, so they are checked for shape and never for value.
"""
import json
import re
import sys
import time
import urllib.request

MCP = "https://searchforpart.com/mcp"
CASES = [("109685", "065225"), ("1673827C91", "065225"), ("RE66153", "RE66153")]


def details(number):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "get_part_details", "arguments": {"part_number": number}}}
    req = urllib.request.Request(MCP, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["result"]["structuredContent"]


failed = 0
for sent, expected in CASES:
    start = time.monotonic()
    try:
        item = details(sent)["item"]
        ok = (item["part_number"] == expected and item["currency"] == "USD"
              and re.fullmatch(r"\d+(\.\d{2})?", item["price"]) and item["stock"]
              and item["url"].startswith("https://searchforpart.com/parts/"))
        got = item["part_number"]
    except Exception as error:  # report every case, then fail at the end
        ok, got = False, repr(error)
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {sent:12} -> {got:12} {(time.monotonic() - start) * 1000:5.0f} ms")
sys.exit(1 if failed else 0)
