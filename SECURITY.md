# Security Policy

## Supported Versions

Active fixes and security updates apply to the `0.x` release line on `main`:

| Version | Supported |
| :--- | :--- |
| `0.1.x` (`main`) | Yes |

## Reporting a Vulnerability

Please do **not** disclose potential security vulnerabilities, credential exposure issues, or exploit proof-of-concepts in public GitHub issues or pull requests.

Instead, report security concerns privately through either of the following channels:

1. Open a private **GitHub Security Advisory** on [flowwallai/flowwall-mcp](https://github.com/flowwallai/flowwall-mcp/security/advisories).
2. Email the FlowWall AI security team at `security@flowwall.ai`.

Include steps to reproduce, the affected component (manifest, client configuration, or local helper script), and any relevant non-sensitive logs.

## Authentication & Credential Hygiene

- **Interactive clients**: Prefer FlowWall's browser **OAuth 2.1** flow on `https://www.flowwall.ai/api/mcp` so short-lived session tokens stay inside your MCP client.
- **Headless automation**: When using scoped API keys (`fwk_...`), inject tokens via environment variables or OS secret managers, use least-privilege scopes, and never commit keys into `.mcp.json`, `.env`, or `batch-manifest.json`.
- **Logs & batch ledgers**: Never commit local `batch-manifest.json` outputs or temporary directories (already ignored via [.gitignore](.gitignore)).

## Security Model of Local Helper Scripts

All helper scripts shipped under `skills/*/scripts/` (`relay_upload.py`, `media_prep.py`, and `validate_manifest.py`) use only the Python 3 standard library:

- **Single-use presigned uploads (`relay_upload.py`)**: Sends local media directly to the single-use `upload_url` returned by `request_asset_upload` without forwarding `Authorization` or `Cookie` headers to object storage, preventing accidental credential leakage across origins.
- **Non-destructive preprocessing (`media_prep.py`)**: Inspects media with `ffprobe` and writes compressed or trimmed copies exclusively inside `.flowwall-tmp/`, never altering or deleting source files in place.
