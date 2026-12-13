import asyncio

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


async def main():
    # client = MultiServerMCPClient({
    #     "jira": {
    #         "transport": "stdio",
    #         "command": "uv",  # or "python"
    #         "args": ["run", "mcp-atlassian"],  # Starts server as subprocess
    #         "cwd": "/Users/mbs0623/Projects/Integrant/mcp-atlassian"  # Your server directory
    #     }
    # })
    client = MultiServerMCPClient({
        "atlassian": {  # Server label (prefixes tool names)
            "transport": "streamable_http",
            "url": "http://localhost:8000/mcp"  # Your running server endpoint
            # headers optional for auth: "headers": {"Authorization": "Bearer token"}
        }
    })

    tools = await client.get_tools()  # Loads Jira tools (search_issues, get_issue, etc.)
    print(f"Loaded {len(tools)} Jira tools: {[t.name for t in tools]}")

    model = ChatOllama(model="gpt-oss", temperature=0)
    # model = ChatOllama(model="llama3.2", temperature=0)
    agent = create_agent(model, tools)

    # Example: Get recent bugs
    # message = """
    #     You will be provided with a Jira bug ticket ID = G7APP-63116.
    #     Using the Jira mcp server, fetch the following information:
    #     Bug descriptions
    #     Steps to reproduce each bug
    #     Observed behaviour
    #     Expected behaviour
    #     """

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
            Get the Jira ticket details for ticket ID = G7APP-63116
            """
    response = await agent.ainvoke({
        "messages": [
            SystemMessage(content=system_message),
            HumanMessage(content=message)
        ]
    })

    print("\n=== Agent Response ===")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
