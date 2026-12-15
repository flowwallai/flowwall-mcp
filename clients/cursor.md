# FlowWall AI for Cursor (and VS Code / Windsurf)

Official guide: https://www.flowwall.ai/mcp/cursor

## 1. Connect Remote HTTP MCP

Add FlowWall to `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (global):

```json
{
  "mcpServers": {
    "flowwall": {
      "type": "http",
      "url": "https://www.flowwall.ai/api/mcp"
    }
  }
}
```

For API key authentication instead of interactive OAuth 2.1:

```json
{
  "mcpServers": {
    "flowwall": {
      "type": "http",
      "url": "https://www.flowwall.ai/api/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_FLOWWALL_API_KEY"
      }
    }
  }
}
```

## 2. Install Active Agent Skills

```bash
npx skills add flowwallai/flowwall-mcp
```

Update installed skills anytime:

```bash
npx skills update
```
