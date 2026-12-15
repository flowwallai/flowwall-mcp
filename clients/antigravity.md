# FlowWall AI for Antigravity

Official guide: https://www.flowwall.ai/mcp/antigravity

## 1. Connect FlowWall Remote MCP

Add FlowWall's Streamable HTTP server to your Antigravity MCP configuration:

```json
{
  "mcpServers": {
    "flowwall": {
      "serverUrl": "https://www.flowwall.ai/api/mcp"
    }
  }
}
```

If using a headless Bearer API key instead of interactive OAuth 2.1, include:

```json
{
  "mcpServers": {
    "flowwall": {
      "serverUrl": "https://www.flowwall.ai/api/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_FLOWWALL_API_KEY"
      }
    }
  }
}
```

## 2. Install the Active Skills

Install globally or into your workspace via `skills.sh`:

```bash
npx skills add flowwallai/flowwall-mcp
```

Update anytime with:

```bash
npx skills check
npx skills update
```

### Local Development / Live Symlink Mount (Contributors)

If you maintain a local clone of `flowwall-mcp`, link its `skills/*` folders directly into your Antigravity skills directory (`~/.gemini/antigravity/skills/` or workspace `.agents/skills/`) so edits take effect immediately on the next conversation turn without re-copying files.
