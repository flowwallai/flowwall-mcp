# Installing FlowWall AI MCP Server (for Cline & AI Coding Agents)

This guide is written for **Cline** and other AI agents performing automated MCP server installation.

**FlowWall AI MCP** is a hosted remote **Streamable HTTP** MCP server. There is nothing to clone, compile, or run locally, and no local GPU is required.

- **Remote Endpoint**: `https://www.flowwall.ai/api/mcp`
- **Transport**: Streamable HTTP (`"type": "streamableHttp"` in Cline)
- **Authentication**: Interactive OAuth 2.1 (recommended, zero manual keys) or scoped Bearer API key (`fwk_...`)
- **Documentation**: https://www.flowwall.ai/mcp
- **Official Registry ID**: `io.github.flowwallai/flowwall-mcp`

---

## Step 1: Choose Authentication Mode

Ask the user which authentication mode they prefer:

1. **Interactive OAuth 2.1 (Recommended)**: No API key needed. Cline connects directly to `https://www.flowwall.ai/api/mcp` and prompts browser sign-in with any FlowWall account (new accounts receive free image and video trials, no credit card required).
2. **Scoped Bearer API Key (`fwk_...`)**: Suitable for headless or CI setups. Ask the user to create a revocable key at https://www.flowwall.ai/developers and provide it for the `Authorization` header.

---

## Step 2: Update `cline_mcp_settings.json`

Locate Cline's MCP settings file:

- **VS Code / JetBrains Extension**: Open the Cline panel -> **MCP Servers** -> **Configure** -> **Configure MCP Servers** (`cline_mcp_settings.json`).
- **Cline CLI**: `~/.cline/data/settings/cline_mcp_settings.json` (or `$CLINE_MCP_SETTINGS_PATH`).

Merge the `"flowwall"` entry into the existing `"mcpServers"` object without removing other servers. Always specify `"type": "streamableHttp"` so Cline uses Streamable HTTP rather than legacy SSE.

### Option A: Interactive OAuth 2.1 (Recommended)

```json
{
  "mcpServers": {
    "flowwall": {
      "type": "streamableHttp",
      "url": "https://www.flowwall.ai/api/mcp",
      "disabled": false
    }
  }
}
```

### Option B: Bearer API Key (`fwk_...`)

```json
{
  "mcpServers": {
    "flowwall": {
      "type": "streamableHttp",
      "url": "https://www.flowwall.ai/api/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_FLOWWALL_API_KEY"
      },
      "disabled": false
    }
  }
}
```

> **UI Alternative**: In Cline's **MCP Servers** -> **Remote Servers** tab, enter Server Name `flowwall`, Server URL `https://www.flowwall.ai/api/mcp`, select Transport Type **Streamable HTTP**, and click **Add Server**.

---

## Step 3: Verify the Connection (0 credits)

Once saved (and OAuth sign-in is completed in the browser if using Option A), verify the server with a read-only call that consumes **0 credits**:

- Call `explore_flowwall` to inspect platform overview and capabilities, or
- Call `get_credit_balance` to verify account authentication, or
- Call `list_node_kinds` to fetch live image, video, audio, and 4K upscaling models.

---

## Optional: Activate FlowWall Production Skills

FlowWall MCP ships six production agent skills (`skills/`) for director craft, DAG canvas architecture, local asset preparation, audio/voice studio, hybrid finishing, and batch video workflows:

- **Server-hosted (zero local install)**: Call `list_skills` with `category="mcp"` and `get_skill` on demand.
- **Local install (`skills.sh`)**: Run `npx skills add flowwallai/flowwall-mcp`.
