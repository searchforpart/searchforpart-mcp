# SearchForPart MCP server: examples
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-searchforpart-searchforpart-mcp-1d2436b2/badge.svg)](https://www.tensorblock.co/mcp/servers/github-searchforpart-searchforpart-mcp-1d2436b2)


[SearchForPart](https://searchforpart.com) sells heavy-duty truck, trailer, reefer, farm tractor and construction
equipment parts. Its **read-only MCP server** lets AI assistants, fleet software and dispatch tools look up the
business, search the parts it sells, and check live stock and price. No sign-in or API key.

| | |
|---|---|
| Endpoint | `https://searchforpart.com/mcp` (MCP Streamable HTTP, JSON-RPC 2.0, POST) |
| Registry | `com.searchforpart/parts-desk` in the [official MCP registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=com.searchforpart) |
| Agent card | https://searchforpart.com/.well-known/agent-card.json |
| Docs | https://searchforpart.com/agents |
| Rate limit | 60 requests per minute per address (429 + `Retry-After: 60` above that) |
| Tracing | optional `X-Correlation-ID` header (1-64 letters, digits, `.`, `-`, `_`), echoed back |

## Tools

| Tool | Returns |
|---|---|
| `get_verified_business_info` | name, registered office, service area, phones, email, policies |
| `list_services_and_pricing` | services and where prices, shipping and returns are stated |
| `search_parts` | up to 10 store items for a part number, cross-reference, model name or words, with price, stock and page link |
| `check_real_time_availability` | stock, price, shipping and lead time for one part number, SKU or model name (e.g. `AD-9`) |
| `find_parts_for_machine` | parts whose listing names a make and model (e.g. Bobcat S175), with an optional kind of part |
| `get_part_details` | the full product page: price, stock, shipping price, returns, specifications, machines it is listed for, numbers it replaces, photos |

Every tool is read only (`readOnlyHint: true`). None returns costs, suppliers or anyone's personal data. Fitment is what the listing states: confirm it by the old
part's number, VIN or serial number.

## Add it to an assistant

- **Claude:** Settings, Connectors, Add custom connector, `https://searchforpart.com/mcp`
- **ChatGPT (developer mode), Cursor, VS Code:** add a remote MCP server with the same address, no authentication

Free reference tables: [parts cross-reference by make](https://searchforpart.com/heavy-duty-parts-statistics), with sources.

## Example prompts

- "Check stock, price and cross-references for an AD-9 air dryer."
- "Which part replaces number 1673827C91, and what does it cost?"
- "Find a fuel pump listed for a John Deere 6410."

There is no VIN tool. [`python_mcp_client.py`](examples/python_mcp_client.py) shows how to decode a VIN with NHTSA's free
service first, then look up parts for that make and model.

## What is in this repository

| Folder | Files |
|---|---|
| [`examples`](examples) | [curl](examples/curl_examples.sh), [Python](examples/python_mcp_client.py), [Google ADK](examples/adk_agent.py), [Cursor config](examples/cursor_mcp.json), [Claude Desktop config](examples/claude_desktop_config.json) |
| [`spec`](spec) | [result schema](spec/part-result-schema.json), [tracing header](spec/correlation-id-contract.yaml), [price options draft](spec/parts-pricing-range.jsonld) |
| [`benchmarks`](benchmarks) | [three live cross-reference checks](benchmarks/cross_ref_test.py) |
| top level | [`example.py`](example.py) (no packages needed), [`ollama_parts.py`](ollama_parts.py) (use with a local Ollama model) |

## Try it with curl

```bash
curl -s https://searchforpart.com/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"check_real_time_availability","arguments":{"part_number":"AD-9"}}}'
```

## Python (standard library only)

```bash
python3 example.py AD-9
python3 example.py --search "air dryer"
```

## Add it to an MCP client

Add a remote (Streamable HTTP) server with the URL `https://searchforpart.com/mcp`. No authorization is needed.

```json
{ "mcpServers": { "searchforpart": { "type": "http", "url": "https://searchforpart.com/mcp" } } }
```

## Ordering

The MCP server does not take orders. Each result has a `url`: send the buyer to that page, or to
https://searchforpart.com/source for a part that is not listed. Phone (424) 291-4578, parts line 24/7
(914) 650-3713, admin@searchforpart.com.

## License

The example code is MIT licensed (see LICENSE). Data returned by the server stays subject to
https://searchforpart.com/policies/terms-of-use.
