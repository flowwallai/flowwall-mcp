# FlowWall AI for OpenClaw

Official guide: https://www.flowwall.ai/mcp/openclaw

## 1. Connect FlowWall Remote MCP

Configure FlowWall's hosted Streamable HTTP endpoint (`https://www.flowwall.ai/api/mcp`) in your OpenClaw MCP server settings using interactive OAuth 2.1 or a scoped Bearer API key (`Authorization: Bearer fwk_...`) from https://www.flowwall.ai/mcp.

## 2. Install & Keep Skills Up to Date

Install via `npx skills`:

```bash
npx skills add flowwallai/flowwall-mcp
```

Or pull directly via GitHub CLI:

```bash
gh skill install flowwallai/flowwall-mcp
```

Check and apply updates cleanly:

```bash
npx skills check
npx skills update
```
