# FlowWall AI for DeepSeek Harness (`dsh`)

Official guide: https://www.flowwall.ai/mcp/deepseek-harness

## 1. Connect FlowWall Remote MCP via Connectors UI (Recommended · OAuth 2.1)

DeepSeek Harness (`dsh v0.3.0-rc.5+` and `v0.4.x`) supports Streamable HTTP OAuth 2.1 with dynamic client registration through its Connectors UI:

1. Open **Plugins → Experimental** in DeepSeek Harness Web or Desktop and enable **Connectors** (`@deepseek-ai/dsh-client-ui-connectors`).
2. Under the **Connectors** section, click **`+` → Add MCP Server** (or click **Import MCP Servers** to bring in an existing FlowWall entry from Antigravity, Claude Code, or Codex).
3. Fill in:
   - **Name**: `flowwall`
   - **Transport**: `URL` (`streamable-http`)
   - **URL**: `https://www.flowwall.ai/api/mcp` *(use the exact `www.` URL — DSH rejects HTTP redirects on OAuth fetches)*
   - **Auth**: `OAuth` *(leave `Client ID` and `Scope` blank for automatic dynamic client registration)*
4. Save, click **Connect** in the server detail pane to approve FlowWall sign-in in your browser, then click **Test connection** to confirm all 66 tools are ready.

## 2. Manual `cordis.patch.yml` Config (OAuth or Headless Bearer Key)

Add a `@deepseek-ai/dsh-mcp-manager/server` row to your profile's `cordis.patch.yml`:

### OAuth 2.1 Row (Interactive Local Web/Desktop Host)

```yaml
- insert:
    - id: mcp-server-flowwall
      name: '@deepseek-ai/dsh-mcp-manager/server'
      config:
        serverName: flowwall
        transport: streamable-http
        url: https://www.flowwall.ai/api/mcp
        oauth:
          credentialKey: mcp-client/flowwall
```

### Headless / Remote SSH Row (Revocable Bearer API Key)

When running DSH without direct browser access to the host web server, use a revocable `fwk_...` key stored in the DSH credentials provider (`FLOWWALL_API_KEY`):

```yaml
- insert:
    - id: mcp-server-flowwall
      name: '@deepseek-ai/dsh-mcp-manager/server'
      config:
        serverName: flowwall
        transport: streamable-http
        url: https://www.flowwall.ai/api/mcp
        headers:
          Authorization: 'Bearer ${credential:FLOWWALL_API_KEY}'
```

## 3. Result Delivery (No Inline MCP Apps UI Needed)

DeepSeek Harness does not currently render inline SEP-1865 / MCP Apps UI cards inside chat. FlowWall tools automatically return slim structured text receipts, signed CDN media URLs (MP4/PNG/MP3), and live `flowwall.ai` web canvas links so you can download deliverables directly or open any generated Flow graph in your browser workspace for visual editing. Image content blocks returned by image tools display as standard chat attachments.

## 4. Optional Local Active Skills

All 6 FlowWall skills are hosted on the remote MCP server out of the box. Because DeepSeek Harness (`@deepseek-ai/dsh-skill-filesystem`) natively scans `.agents/skills` and `.dsh/skills`, you can also install them locally for offline `ffmpeg` prep and batch manifest helpers:

```bash
npx skills add flowwallai/flowwall-mcp
```
