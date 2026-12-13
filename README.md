# LangChain Agents PoC

Proof-of-concept AI agents built with **LangChain 1.x**. They show how to give an LLM tools: Jira access via **MCP**, live web search, and a private knowledge base via **RAG**. All PoCs run on a **local LLM through Ollama**, so no data has to leave your machine. Each PoC can switch to OpenAI by changing one line.

## Highlights

| PoC | What it demonstrates | Entry point |
| --- | --- | --- |
| 🎫 **Jira MCP Agent** | Agent that calls Jira/Confluence tools exposed by an MCP server, for example to fetch and summarise a ticket by ID | `mcp_agent.py`, `mcp_docker_gateway.py`, `mcp_with_llm.py` |
| 🔎 **Web Search Agent** | Tool-calling agent that searches the web (Tavily) and returns a **typed, structured answer with sources** | `search_agent.py` |
| 🧠 **ReAct Search Agent** | The same task using the classic ReAct (Thought → Action → Observation) loop with Pydantic output parsing | `react_search_agent.py` |
| 📚 **RAG Pipeline** | Ingest documents into a Pinecone vector store, then answer questions grounded in them. Compares a plain LLM, manual RAG, and LCEL RAG | `rag/ingestion.py`, `rag/rag_retrieval.py` |
| ⚙️ **Agent internals** | The ReAct loop and native tool calling (`bind_tools`) implemented by hand, without the agent framework | `react_algo/` |
| ✍️ **Prompt chain** | Basic `PromptTemplate \| LLM` chain | `main.py` |

## Architecture at a glance

```
            ┌──────────────┐     tools      ┌───────────────────────────────┐
 User  ───▶ │  LangChain   │ ─────────────▶ │ MCP server (Jira/Confluence)  │
 query      │    Agent     │                │ Tavily web search             │
            │ (create_agent│ ◀───────────── │ Pinecone vector store (RAG)   │
            │  / ReAct)    │  observations  └───────────────────────────────┘
            └──────┬───────┘
                   │ reasoning
                   ▼
          LLM: Ollama (gpt-oss / llama3.2)  or  OpenAI
```

## Tech stack

- **Python 3.13** with [`uv`](https://docs.astral.sh/uv/) for dependency management
- **LangChain 1.x**: `create_agent`, `ToolStrategy` structured output, LCEL, `langchain-classic` ReAct
- **LLMs**: [Ollama](https://ollama.com/) (`gpt-oss`, `llama3.2`) or OpenAI
- **MCP**: `langchain-mcp-adapters` with the Docker Desktop MCP Gateway (Atlassian server) or a streamable HTTP server
- **Search**: Tavily
- **Vector DB**: Pinecone

## Getting started

### 1. Prerequisites

- Python 3.13+ and `uv`
- Ollama running locally, with the models pulled:
  ```bash
  ollama pull gpt-oss
  ollama pull llama3.2
  ```
- For the MCP PoCs: Docker Desktop with **MCP Toolkit** enabled and the **Atlassian** server added and configured. See [DOCKER_MCP_GUIDE.md](DOCKER_MCP_GUIDE.md).
- API keys as needed: Tavily (search), Pinecone (RAG), OpenAI (optional)

### 2. Install

```bash
git clone git@github.com:MohamedSaidSherif/langchain-course.git
cd langchain-course
uv sync
source .venv/bin/activate
```

### 3. Configure

Create a `.env` file in the project root. It is git-ignored.

```dotenv
TAVILY_API_KEY=...        # search_agent.py, react_search_agent.py
PINECONE_API_KEY=...      # rag/*
INDEX_NAME=...            # Pinecone index name used by rag/*
OPENAI_API_KEY=...        # optional, only if you switch to OpenAI models
```

> **Pinecone index dimension** must match the embedding model. `llama3.2` embeddings are 3072-dimensional.

## Running the PoCs

### 🎫 Jira MCP Agent

```bash
python test_mcp_gateway.py     # sanity check: lists Jira/Confluence tools from the Docker MCP Gateway
python mcp_agent.py            # agent fetches a Jira ticket via the Docker MCP Gateway
python mcp_docker_gateway.py   # same, and also prints the available Jira tools
python mcp_with_llm.py         # same agent, against an MCP server at http://localhost:8000/mcp
```

The agent loads every tool exposed by the MCP server, and the LLM decides which one to call (for example `jira_get_issue`). To query another ticket, change the ticket ID in the `message` variable.

### 🔎 Web Search Agent (structured output)

```bash
python search_agent.py
python react_search_agent.py   # ReAct variant
```

Both return an `AgentResponse` (see [`schemas.py`](schemas.py)):

```python
class AgentResponse(BaseModel):
    answer: str
    sources: List[Source]   # each Source has a url
```

### 📚 RAG

```bash
cd rag
python ingestion.py        # chunk mediumblog1.txt, embed it, and upsert into Pinecone
python rag_retrieval.py    # compare: raw LLM vs RAG without LCEL vs RAG with LCEL
```

### ⚙️ Agent internals

Run these from the project root:

```bash
python -m react_algo.react_algo                                # hand-rolled ReAct loop
python -m react_algo.react_algo_with_langchain_tool_calling    # native tool calling with bind_tools
```

[`callbacks.py`](callbacks.py) logs every prompt sent to the LLM and every response, which makes the reasoning loop visible.

### ✍️ Prompt chain

```bash
python main.py
```

## Switching LLM provider

Every script defines its model in one line. Swap the commented alternative in:

```python
llm = ChatOllama(model="gpt-oss", temperature=0)        # local
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0) # cloud
```

## Project structure

```
.
├── main.py                     # Prompt template → LLM chain
├── search_agent.py             # Tool-calling agent + structured output
├── react_search_agent.py       # ReAct agent + Pydantic output parser
├── mcp_agent.py                # Jira agent via Docker MCP Gateway
├── mcp_docker_gateway.py       # Jira agent + tool discovery
├── mcp_with_llm.py             # Jira agent via streamable HTTP MCP server
├── test_mcp_gateway.py         # MCP gateway connectivity check
├── schemas.py                  # Pydantic response schemas
├── prompt.py                   # ReAct prompt with format instructions
├── callbacks.py                # LLM prompt/response logging
├── react_algo/                 # ReAct & tool calling from scratch
├── rag/                        # Ingestion + retrieval (Pinecone)
└── DOCKER_MCP_GUIDE.md         # Setting up MCP servers in Docker Desktop
```

## Notes

- These are **PoCs**: inputs such as queries and ticket IDs are hardcoded in each script for easy demos.
- Code style uses `black .` and `isort .`.
