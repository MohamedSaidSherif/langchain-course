# LangChain Course Project - AI Agent Guidelines

## Project Overview
This is a LangChain learning project focusing on AI agents with web search capabilities. The codebase demonstrates two key patterns:
1. **Prompt-based LLM chains** ([main.py](../main.py)) - Basic prompt template → LLM pipelines
2. **Agent-based search** ([search_agent.py](../search_agent.py)) - Tool-using agents with structured outputs

## Environment & Dependencies

### Python Environment
- **Python 3.13+** required (see `.python-version`)
- **Package manager**: Uses `uv` for dependency management (evidenced by `uv.lock`)
- **Virtual environment**: `.venv/` directory for isolated dependencies

### Key Dependencies
- **LangChain ecosystem**: Core library + integrations for Ollama, OpenAI, and Tavily
- **LLM providers**: Supports both local (Ollama) and cloud (OpenAI) models
- **Search integration**: Tavily for web search capabilities
- **Code quality**: Black (formatter) and isort (import sorter)

### Configuration
- `.env` file stores API keys (OPENAI_API_KEY, TAVILY_API_KEY, etc.)
- Environment loaded via `python-dotenv` - always call `load_dotenv()` at module start

## Development Workflows

### Running Scripts
```bash
# Main LLM chain example
python main.py

# Agent search example
python search_agent.py
```

### Code Formatting
```bash
black .           # Format all Python files
isort .           # Sort imports
```

### Model Selection Pattern
Both files demonstrate model switching via commented alternatives:
```python
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)  # Cloud option
llm = ChatOllama(model="llama3.2", temperature=0)       # Local option
```
Keep both patterns for flexibility; comment out the unused one.

## Code Patterns & Conventions

### LangChain Chain Pattern (main.py)
```python
# Standard pipeline: PromptTemplate → LLM
summary_prompt_template = PromptTemplate(
    input_variables=["information"], 
    template=summary_template
)
chain = summary_prompt_template | llm
response = chain.invoke(input={"information": information})
```
- Use pipe operator (`|`) for LangChain component composition
- Always specify `input_variables` in PromptTemplate
- Access response via `.content` attribute

### Agent with Structured Output (search_agent.py)
```python
# Define Pydantic schemas for structured responses
class AgentResponse(BaseModel):
    answer: str = Field(description="...")
    sources: List[Source] = Field(default_factory=list, description="...")

# Create agent with response formatting
agent = create_agent(
    model=llm, 
    tools=tools, 
    response_format=ToolStrategy(AgentResponse)
)
```
- **Critical**: Use `ToolStrategy` wrapper for structured output schemas
- All schemas inherit from `pydantic.BaseModel` with Field descriptors
- Nested schemas (like `Source` inside `AgentResponse`) are fully supported

### Tool Definition
Two approaches demonstrated:
1. **Custom tool**: Use `@tool` decorator with proper docstring and type hints
2. **Built-in tool**: Use `TavilySearch()` directly from langchain_tavily

When creating custom tools:
```python
@tool
def search(query: str) -> str:
    """
    Tool that searches over internet  # <-- Description shown to LLM
    Args:
        query: the query to search for
    Returns:
        The search result
    """
    # Implementation
```

### Model Naming
- Ollama models: `"llama3.2"`, `"gpt-oss"` (custom local names)
- OpenAI models: `"gpt-4o-mini"` (official API names)
- Always set `temperature=0` for deterministic outputs in examples

## Project Structure
- `main.py` - Demonstrates basic LLM chain with prompt templates
- `search_agent.py` - Shows agent creation with tools and structured outputs
- `pyproject.toml` - Project metadata and dependencies
- `.env` - API keys (never commit)
- `uv.lock` - Locked dependency versions

## Important Notes
- This is a **learning/course project**, not production code - examples are self-contained
- No test suite currently exists
- No CLI argument parsing - examples use hardcoded data
- Agent responses in `search_agent.py` return full message objects; parse with `.content` or structured fields
