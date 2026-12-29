#!/usr/bin/env bash
# Runnable calls to the SearchForPart MCP server. Read only, no key. Needs curl and python3 (for pretty printing).
set -euo pipefail
MCP="https://searchforpart.com/mcp"

call() {  # call <tool> <json arguments>
  curl -sS --fail "$MCP" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -H 'X-Correlation-ID: example-curl-1' \
    -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"$1\",\"arguments\":$2}}" \
  | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["result"]["structuredContent"], indent=2))'
}

echo "== 1. Part number or model name: stock and price"
call check_real_time_availability '{"part_number":"AD-9"}'

echo "== 2. Cross-reference: another maker's number, resolved to the part sold here"
call get_part_details '{"part_number":"1673827C91"}'

echo "== 3. Machine fitment: parts listed for a make and model"
call find_parts_for_machine '{"make":"John Deere","model":"6410","part_type":"fuel pump"}'

echo "== 4. The same search as plain JSON over GET (no MCP)"
curl -sS --fail --get https://searchforpart.com/api/v1/parts --data-urlencode 'q=RE66153' --data-urlencode 'limit=1' | python3 -m json.tool
