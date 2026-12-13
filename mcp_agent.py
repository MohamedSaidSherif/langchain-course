import asyncio

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

load_dotenv()


async def main():
    # RECOMMENDED: Use Docker MCP Gateway (if you added servers in Docker Desktop GUI)
    # This approach works with servers added via Docker Desktop's MCP Toolkit
    mcp_client = MultiServerMCPClient({
        "docker-gateway": {
            "transport": "stdio",
            "command": "docker",
            "args": ["mcp", "gateway", "run"],
        }
    })

    # ALTERNATIVE: Run MCP server as subprocess (if you have server code locally)
    # mcp_client = MultiServerMCPClient({
    #     "jira": {
    #         "transport": "stdio",
    #         "command": "uv",  # or "python"
    #         "args": ["run", "mcp-atlassian"],  # Starts server as subprocess
    #         "cwd": "/Users/mbs0623/Projects/Integrant/mcp-atlassian"  # Your server directory
    #     }
    # })

    tools = await mcp_client.get_tools()
    print(f"Loaded {len(tools)} Jira tools: {[t.name for t in tools]}")

    # Create agent with tools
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
            SystemMessage(content=system_message),
            HumanMessage(content=message)
        ]
    })

    # Print the final message
    print("\n=== Agent Response ===")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
