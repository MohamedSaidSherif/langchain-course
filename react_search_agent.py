from dotenv import load_dotenv
from langchain_classic import hub
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.output_parsers.pydantic import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_ollama import ChatOllama
from langchain_tavily import TavilySearch

from prompt import REACT_PROMPT_WITH_FORMAT_INSTRUCTIONS
from schemas import AgentResponse

load_dotenv()


def main():
    print("React Search Agent is running...")

    output_parser = PydanticOutputParser(pydantic_object=AgentResponse)

    # Pull the ReAct prompt from LangChain Hub
    # react_prompt = hub.pull("hwchase17/react")

    react_prompt_with_format_instructions = PromptTemplate(
        template=REACT_PROMPT_WITH_FORMAT_INSTRUCTIONS,
        input_variables=[
            "tools",
            "tool_names",
            "input",
            "agent_scratchpad",
        ],
    ).partial(format_instructions=output_parser.get_format_instructions())

    # Setup tools
    tools = [TavilySearch()]

    # Setup LLM
    llm = ChatOllama(model="gpt-oss", temperature=0)

    # Create ReAct agent
    agent = create_react_agent(
        llm=llm, tools=tools, prompt=react_prompt_with_format_instructions
    )
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    extract_output = RunnableLambda(lambda x: x["output"])
    parse_output = RunnableLambda(lambda x: output_parser.parse(x))
    chain = agent_executor | extract_output | parse_output

    # Run agent
    response = chain.invoke(
        input={
            "input": "search for 3 job postings for an ai engineer using langchain in the bay area on linkedin and list their details",
        },
    )

    print(response)


if __name__ == "__main__":
    main()
