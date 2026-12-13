import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableLambda
from langchain_ollama import ChatOllama
from langchain_tavily import TavilySearch
from tavily import TavilyClient

from schemas import AgentResponse

load_dotenv()


@tool
def search(query: str) -> str:
    """
    Tool that searches over internet
    Args:
        query: the query to seach for
    Returns:
        The search result
    """
    print(f"Searching for {query}")
    tavily = TavilyClient()
    return tavily.search(query=query)


def main():
    # tools = [search] # This using tavily lib
    tools = [TavilySearch()]  # this using tavily built in tool inside langchain
    llm = ChatOllama(model="gpt-oss")
    # llm = ChatOllama(model="llama3.2")

    agent = create_agent(
        model=llm, tools=tools, response_format=ToolStrategy(AgentResponse)
    )

    # extract_output = RunnableLambda(lambda x: x["structured_response"])
    # chain = agent | extract_output

    response = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="search for 3 job postings for an ai engineer using langchain in the bay area on linkedin and list their details"
                )
            ]
        }
    )

    print(response["structured_response"])


if __name__ == "__main__":
    main()
