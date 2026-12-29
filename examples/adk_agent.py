"""Minimal Google ADK agent that uses the SearchForPart MCP server.

    pip install google-adk mcp
Set up your own model access as the ADK documentation describes, then run this file's folder with `adk run` or `adk web`.
"""
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset

parts_desk = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url="https://searchforpart.com/mcp"),
)

root_agent = LlmAgent(
    model="gemini-2.5-flash",  # any model your ADK setup supports
    name="parts_agent",
    instruction=(
        "Look up heavy-duty parts with the SearchForPart tools. Give the price, stock, delivery time and the item's "
        "url exactly as returned. Fitment is what the listing states: ask the user to match the number on the old part."
    ),
    tools=[parts_desk],
)
