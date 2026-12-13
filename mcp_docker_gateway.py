"""
Example of using MCP servers through Docker Desktop's MCP Gateway.

When you add an MCP server (like Atlassian) from Docker Desktop GUI,
it becomes available through the Docker MCP Gateway.
"""

import asyncio
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


async def main():
    """
    This configuration uses Docker Desktop's MCP Gateway.
    The gateway runs when you execute 'docker mcp gateway run'.
    """

    # Option 1: Using Docker MCP Gateway (requires Docker Desktop with MCP enabled)
    # The gateway aggregates all MCP servers you've added in Docker Desktop GUI
    client = MultiServerMCPClient({
        "docker-gateway": {
            "transport": "stdio",
            "command": "docker",
            "args": ["mcp", "gateway", "run"],
        }
    })

    # Get all tools from the gateway (includes Jira, Confluence, etc.)
    tools = await client.get_tools()
    print(f"\n=== Loaded {len(tools)} tools from Docker MCP Gateway ===")

    # Filter to show only Jira tools
    jira_tools = [t for t in tools if t.name.startswith('jira_')]
    print(f"Jira tools available: {len(jira_tools)}")
    for tool in jira_tools[:5]:  # Show first 5
        print(f"  - {tool.name}")

    if len(jira_tools) > 5:
        print(f"  ... and {len(jira_tools) - 5} more")

    # Create agent with LLM and tools
    llm = ChatOllama(model="gpt-oss", temperature=0)
    agent = create_agent(model=llm, tools=tools)

    # Example: Query a Jira ticket
    system_message = """
        You are an assistant that has access to the JIRA using the Jira MCP Server.
        This Jira MCP Server has the following tools:
        1. jira_get_issue
        2. jira_search
        
        and other jira related tools.
        
        Use them to get the ticket information when user provides a ticket ID.
    """
    message = """
    Get the Jira ticket details for ticket ID = G7APP-63116.
    """

    print("\n=== Sending request to agent ===")
    response = await agent.ainvoke({
        "messages": [
            HumanMessage(content=system_message),
            HumanMessage(content=message)
        ]
    })

    print("\n=== Agent Response ===")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())

