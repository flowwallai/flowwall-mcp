# FlowWall AI for OpenAI Codex

Official guide: https://www.flowwall.ai/mcp/codex

## 1. Configure Remote Streamable HTTP MCP

Add FlowWall to your Codex configuration (`~/.codex/config.toml`):

### OAuth 2.1 (Recommended for Interactive Sessions)

```toml
[mcp_servers.flowwall]
url = "https://www.flowwall.ai/api/mcp"
```

### Bearer API Key (Headless CLI & Automated Runs)

Create an API key at https://www.flowwall.ai/mcp and export it in your environment:

```toml
[mcp_servers.flowwall]
url = "https://www.flowwall.ai/api/mcp"
bearer_token_env_var = "FLOWWALL_MCP_API_KEY"
```

## 2. Install & Update Active Skills

Install all six FlowWall skills for Codex:

```bash
npx skills add flowwallai/flowwall-mcp
# or via GitHub CLI
gh skill install flowwallai/flowwall-mcp
```

Check for upstream updates anytime:

```bash
npx skills check
npx skills update
```
