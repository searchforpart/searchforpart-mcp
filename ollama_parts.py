"""Ask a SearchForPart model on Ollama with live price and stock from https://searchforpart.com/mcp (read only, no key).
Start Ollama, then:  ollama pull searchforpart/parts-search  &&  python3 ollama_parts.py searchforpart/parts-search "Do you have a Bendix AD-9 air dryer?"
Set NOTOOLS=1 to talk to the model without the store connection."""
import json, os, re, sys, urllib.request
H = "http://" + os.environ.get("OLLAMA_HOST", "127.0.0.1:11434"); MCP = "https://searchforpart.com/mcp"
def post(u, d, t=600):
    r = urllib.request.Request(u, json.dumps(d).encode(), {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "searchforpart-ollama/1.0"})
    return json.load(urllib.request.urlopen(r, timeout=t))
def tools():
    l = post(MCP, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]
    keep = {"search_parts", "find_parts_for_machine", "get_part_details"}
    return [{"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["inputSchema"]}} for t in l if t["name"] in keep]
def call(n, a):
    try: r = post(MCP, {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": n, "arguments": a}}, 30)
    except Exception as e: return "tool error: %s" % e
    if "error" in r: return "tool error: " + str(r["error"].get("message"))
    return slim(" ".join(c.get("text", "") for c in r["result"].get("content", [])))
KEEP = ("name", "part_number", "price", "stock", "shipping_price", "lead_time", "returns", "listed_for", "replaces_numbers", "listing_line", "matched_line", "url")
def slim(t):
    """only what a buyer needs: small models read less and answer faster"""
    try: d = json.loads(t)
    except Exception: return t[:2500]
    def one(i): return {k: (v[:25] if isinstance(v, list) else v) for k, v in i.items() if k in KEEP and v not in ("", [], None)}
    if isinstance(d, dict) and isinstance(d.get("item"), dict): return json.dumps(one(d["item"]))
    l = d if isinstance(d, list) else d.get("items") if isinstance(d, dict) else None
    if isinstance(l, list): return json.dumps([one(i) for i in l[:4]]) if l else "No item found in the store."
    return t[:2500]
LIVE = """You are the parts assistant of SearchForPart (https://searchforpart.com), a store for new heavy-duty truck, trailer, reefer, farm tractor and construction equipment parts.
You are connected to the live store. For every part question your first step is a tool call: search_parts for a number or a part name, find_parts_for_machine for a make and model, get_part_details for a fit question.
Then answer in short sentences with the name, the price, the stock and the exact url from the tool result. A price, number, stock or fit may only come from a tool result. If the tool finds nothing, say so and give the parts desk: (914) 650-3713.
Fit: start with "Number match", "Listed for your machine", "Not listed for your machine" or "Not enough information", and ask for the number on the old part. Never promise a fit.
Only a symptom: name one likely part as a guess and ask for make, model and the number on the old part.
For a car, SUV or pickup (Toyota, Honda, Ford F-150 and so on) do not call a tool. Answer: We do not sell car, SUV or pickup parts. Never ask for card numbers."""
def chat(model, msgs, tl):
    if tl and not any(m["role"] == "system" for m in msgs): msgs.insert(0, {"role": "system", "content": LIVE})
    log = []
    for _ in range(5):
        d = {"model": model, "messages": msgs, "stream": False, "options": {"num_thread": 3}}
        if tl: d["tools"] = tl
        if os.environ.get("NOTHINK"): d["think"] = False
        m = post(H + "/api/chat", d)["message"]; msgs.append({k: v for k, v in m.items() if k != "thinking"})
        if not m.get("tool_calls"): break
        for c in m["tool_calls"]:
            f = c["function"]; out = call(f["name"], f["arguments"]); log.append((f["name"], f["arguments"], out)); msgs.append({"role": "tool", "tool_name": f["name"], "content": out})
    return re.sub(r"<think>.*?</think>", "", m.get("content", ""), flags=re.S).strip(), log
if __name__ == "__main__":
    tl = [] if os.environ.get("NOTOOLS") else tools(); msgs = []
    for q in sys.argv[2:]:
        msgs.append({"role": "user", "content": q}); a, log = chat(sys.argv[1], msgs, tl)
        print(">>", q); [print("   [tool]", n, json.dumps(x)) for n, x, _ in log]; print("<<", a, "\n")
