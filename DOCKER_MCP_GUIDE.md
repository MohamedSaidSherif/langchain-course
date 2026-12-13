# How to Run MCP Servers from Docker Desktop

## ✅ What You've Done So Far

When you added the **Atlassian MCP Server** from Docker Desktop GUI's "MCP Toolkit", Docker Desktop:
1. ✅ **Downloaded the MCP server container** (`mcp/atlassian`)
2. ✅ **Registered it in the catalog** (available for use)
3. ✅ **Made 42 tools available** (31 Jira + 11 Confluence tools)

## 🚀 How to Use It

### The servers **DO NOT run automatically**. You have 3 options:

---

## Option 1: Docker MCP Gateway (Recommended ✨)

This is what you should use with Docker Desktop's MCP servers.

### How It Works:
- The gateway starts when your Python code runs
- It automatically manages all MCP servers you added in Docker Desktop
- Servers run as Docker containers on-demand
- Cleans up automatically when done

### Code Example:
```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "docker-gateway": {
        "transport": "stdio",
        "command": "docker",
        "args": ["mcp", "gateway", "run"],
    }
})

tools = await client.get_tools()  # Gets all 49 tools (42 Atlassian + 7 internal)
```

### Test It:
```bash
python mcp_docker_gateway.py
```

**Status**: ✅ Working! (I just tested it successfully)

---

## Option 2: Manual Docker Command (For Testing)

You can manually test MCP tools from the terminal:

### List Available Tools:
```bash
docker mcp tools ls
```

### Test a Specific Tool:
```bash
docker mcp tools call jira_get_all_projects
```

### Inspect Tool Details:
```bash
docker mcp tools inspect jira_get_issue
```

**This is useful for debugging, but not for production code.**

---

## Option 3: Direct Container Run (Advanced)

You can run the MCP server container directly:

```bash
docker run --rm -i \
  -e JIRA_URL="https://your-company.atlassian.net" \
  -e JIRA_API_TOKEN="your-token" \
  -e JIRA_USERNAME="your-email@company.com" \
  mcp/atlassian
```

**Not recommended** - the gateway (Option 1) handles this automatically.

---

## 🔧 Configuration Required

### For Jira/Confluence tools to work, you need:

1. **Set up secrets in Docker Desktop:**
   - Open Docker Desktop → Settings → MCP
   - Add your Jira credentials:
     - `JIRA_URL`: `https://your-company.atlassian.net`
     - `JIRA_USERNAME`: Your email
     - `JIRA_API_TOKEN`: Generate from Atlassian account settings
     - (Same for Confluence if needed)

2. **Or set environment variables:**
   ```bash
   export JIRA_URL="https://your-company.atlassian.net"
   export JIRA_USERNAME="your-email@company.com"
   export JIRA_API_TOKEN="your-api-token"
   ```

---

## 📁 File Examples

### ✅ `mcp_docker_gateway.py` (NEW - Use This!)
Uses Docker MCP Gateway - servers managed by Docker Desktop

### 🔧 `mcp_agent.py` (OLD - Subprocess approach)
Runs MCP server as subprocess - requires server code locally

### 🔧 `mcp_with_llm.py` (OLD - HTTP approach)
Requires manually starting HTTP server first

---

## 🎯 Quick Start

1. **Add MCP Server in Docker Desktop GUI** ✅ (You already did this)
   - Docker Desktop → MCP Toolkit → Add Atlassian

2. **Configure Credentials** (Do this next)
   - Docker Desktop → Settings → MCP → Secrets
   - Add JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN

3. **Run Your Code**
   ```bash
   python mcp_docker_gateway.py
   ```

4. **The Gateway Handles Everything**
   - Starts containers on-demand
   - Routes tool calls
   - Cleans up automatically

---

## 🔍 Verify Everything Works

```bash
# Check available tools
docker mcp tools ls

# Should show 42 tools (31 Jira + 11 Confluence)
# If you see them, the server is properly registered!

# Test a simple tool
docker mcp tools call jira_get_all_projects
```

---

## 💡 Key Insight

**Docker Desktop MCP Toolkit** = Catalog/Registry  
**Docker MCP Gateway** = Runtime that executes the servers  

When you add a server in the GUI, it's **registered** but not **running**.  
The gateway **runs it on-demand** when your code calls tools.

---

## ❓ Troubleshooting

### "No tools available"
- Make sure you added the server in Docker Desktop GUI
- Run `docker mcp tools ls` to verify

### "Authentication failed"
- Set up credentials in Docker Desktop → Settings → MCP → Secrets
- Or set environment variables (JIRA_URL, JIRA_API_TOKEN, etc.)

### "Container not found"
- Docker Desktop may need to pull the image
- Run `docker mcp gateway run` once manually to trigger setup

---

## 📚 Summary

✅ **You don't need to "run" anything manually** when using the gateway approach  
✅ **The code in `mcp_docker_gateway.py` is ready to use**  
✅ **Just configure your Jira credentials and it will work**  

The gateway is like a smart proxy that:
1. Receives tool calls from your Python code
2. Starts the appropriate Docker container
3. Forwards the call to the container
4. Returns the result
5. Cleans up

**You're all set!** 🎉

