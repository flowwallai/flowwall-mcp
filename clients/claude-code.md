# FlowWall AI for Claude Code & Claude Desktop

Official guide: https://www.flowwall.ai/mcp/claude

## Option 1: Install as a Claude Code Plugin (Recommended — MCP + All 6 Skills + Auto-Updates)

Inside Claude Code, register the FlowWall AI marketplace and install the bundled plugin:

```text
/plugin marketplace add flowwallai/flowwall-mcp
/plugin install flowwall@flowwallai
```

This configures the remote HTTP MCP server (`https://www.flowwall.ai/api/mcp`) and installs all six active Agent Skills under `skills/`.

### Enable Automatic Background Skill & Plugin Updates

Third-party Claude Code marketplaces have auto-update disabled by default. To receive background updates and in-session `/reload-plugins` notifications whenever `flowwallai/flowwall-mcp` releases a new version:

1. Run `/plugin`, open the **Marketplaces** tab, select `flowwallai`, and toggle **Auto-update** on; **or**
2. Add the marketplace config to your Claude settings (`~/.claude/settings.json`):

```json
{
  "extraKnownMarketplaces": {
    "flowwallai": {
      "source": {
        "source": "github",
        "repo": "flowwallai/flowwall-mcp"
      },
      "autoUpdate": true
    }
  }
}
```

When a new version lands, Claude Code notifies you with `Plugin updated: flowwall · Run /reload-plugins to apply`.

To update manually anytime:

```text
/plugin marketplace update flowwallai
```

---

## Option 2: Connect Remote MCP Only (Interactive OAuth 2.1 or API Key)

### Interactive OAuth 2.1 (Recommended for Personal Use & Free Trials)

```bash
claude mcp add --transport http flowwall https://www.flowwall.ai/api/mcp
```

Trigger an interactive OAuth sign-in on first tool use (`/mcp` -> authenticate with your FlowWall account).

### Headless Bearer API Key (`fwk_...`)

Generate a revocable scoped key at https://www.flowwall.ai/mcp and pass it via header:

```bash
claude mcp add --transport http flowwall https://www.flowwall.ai/api/mcp \
  --header "Authorization: Bearer YOUR_FLOWWALL_API_KEY"
```

> **Note**: API key authentication is designed for headless automation and does not consume new-account OAuth free-trial buckets.

If you installed MCP standalone without the plugin, install the skills separately via `skills.sh` or GitHub CLI:

```bash
npx skills add flowwallai/flowwall-mcp
# or
gh skill install flowwallai/flowwall-mcp
```
