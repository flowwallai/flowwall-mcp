# Standalone Official CLI Package

The official lightweight FlowWall CLI (`@flowwall/cli`, binaries `flowwall` and `fw`) has graduated to its dedicated standalone open-source repository:

- **GitHub Repository**: [`flowwallai/flowwall-cli`](https://github.com/flowwallai/flowwall-cli)
- **Install (GitHub-native, no npm registry required)**: `npm install -g github:flowwallai/flowwall-cli` (or prebuilt GitHub Release tarball `https://github.com/flowwallai/flowwall-cli/releases/latest/download/flowwall-cli.tgz`)
- **Landing Page**: [FlowWall CLI](https://www.flowwall.ai/cli)

## Relationship with Skill Helper Scripts

Today, this repository continues to ship zero-dependency Python 3 standard-library scripts directly inside skills (`skills/flowwall-asset-bridge/scripts/relay_upload.py`, `skills/flowwall-asset-bridge/scripts/media_prep.py`, and `skills/flowwall-batch-factory/scripts/validate_manifest.py`) so every agent host can execute them without package installation.

Both `@flowwall/cli` and the bundled Python skill helpers share 100% compatibility across:
1. Signed 10-file batch relay uploads, non-destructive `.flowwall-tmp/` FFmpeg media preprocessing, and `batch-manifest.json` (schema v1.0) checkpoint ledgers.
2. Live server schema discovery and passthrough (`flowwall mcp tools` / `flowwall mcp call`) without breaking `skills.sh`, `gh skill`, or Claude Code Plugin Marketplace discovery.
