#!/usr/bin/env python3
"""SearchForPart MCP calls with `requests` only (pip install requests). Read only, no key.

    python3 python_mcp_client.py part AD-9
    python3 python_mcp_client.py cross 1673827C91
    python3 python_mcp_client.py machine "John Deere" 6410 "fuel pump"
    python3 python_mcp_client.py vin "1FUJGLDR*C"

The server has no VIN tool. The `vin` command decodes the VIN with NHTSA's free vPIC service, then asks the
server for parts listed for that make and model. That is a starting point, not a confirmed fit: a result can be
listed for other model years, so read `listed_for` and match the number on the old part.
"""
import json
import sys
import uuid

import requests

MCP = "https://searchforpart.com/mcp"
VPIC = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/"


def tool(name, **arguments):
    reply = requests.post(
        MCP,
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
              "params": {"name": name, "arguments": arguments}},
        headers={"X-Correlation-ID": uuid.uuid4().hex[:16]},
        timeout=30,
    )
    reply.raise_for_status()  # 429 means more than 60 requests a minute: wait for Retry-After
    body = reply.json()
    if "error" in body:
        raise RuntimeError(body["error"])
    if body["result"].get("isError"):
        raise RuntimeError(body["result"]["content"][0]["text"])
    return body["result"]["structuredContent"]


def parts_for_vin(vin):
    reply = requests.get(VPIC + requests.utils.quote(vin, safe="*"), params={"format": "json"}, timeout=30)
    reply.raise_for_status()
    row = reply.json()["Results"][0]
    vehicle = {k: row.get(k) for k in ("ModelYear", "Make", "Model", "EngineManufacturer", "EngineModel")}
    if not (vehicle["Make"] and vehicle["Model"]):
        return {"vehicle": vehicle, "parts": None}
    return {"vehicle": vehicle, "parts": tool("find_parts_for_machine", make=vehicle["Make"], model=vehicle["Model"])}


def main(argv):
    if len(argv) == 2 and argv[0] == "part":
        return tool("check_real_time_availability", part_number=argv[1])
    if len(argv) == 2 and argv[0] == "cross":
        return tool("get_part_details", part_number=argv[1])
    if len(argv) in (3, 4) and argv[0] == "machine":
        extra = {"part_type": argv[3]} if len(argv) == 4 else {}
        return tool("find_parts_for_machine", make=argv[1], model=argv[2], **extra)
    if len(argv) == 2 and argv[0] == "vin":
        return parts_for_vin(argv[1])
    sys.exit(__doc__)


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1:]), indent=2))
