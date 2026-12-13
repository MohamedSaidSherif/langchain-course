"""
Simple test to verify Docker MCP Gateway is working correctly.
This script just lists available tools without making any API calls.
"""

import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main():
    print("🔍 Connecting to Docker MCP Gateway...")

    client = MultiServerMCPClient({
        "docker-gateway": {
            "transport": "stdio",
            "command": "docker",
            "args": ["mcp", "gateway", "run"],
        }
    })

    print("📦 Loading tools from gateway...")
    tools = await client.get_tools()

    print(f"\n✅ SUCCESS! Loaded {len(tools)} tools\n")

    # Categorize tools
    jira_tools = [t for t in tools if t.name.startswith('jira_')]
    confluence_tools = [t for t in tools if t.name.startswith('confluence_')]
    mcp_tools = [t for t in tools if t.name.startswith('mcp-')]

    print(f"📊 Tool Breakdown:")
    print(f"   • Jira tools: {len(jira_tools)}")
    print(f"   • Confluence tools: {len(confluence_tools)}")
    print(f"   • MCP internal tools: {len(mcp_tools)}")
    print(f"   • Other tools: {len(tools) - len(jira_tools) - len(confluence_tools) - len(mcp_tools)}")

    print(f"\n🔧 Sample Jira Tools:")
    for tool in jira_tools[:5]:
        print(f"   • {tool.name}")

    print(f"\n🔧 Sample Confluence Tools:")
    for tool in confluence_tools[:3]:
        print(f"   • {tool.name}")

    print(f"\n💡 Next Steps:")
    print(f"   1. Configure Jira credentials (see DOCKER_MCP_GUIDE.md)")
    print(f"   2. Run mcp_docker_gateway.py to test actual Jira queries")
    print(f"   3. Check 'docker mcp tools ls' to see all available tools")


if __name__ == "__main__":
    asyncio.run(main())

