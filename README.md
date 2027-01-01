<div align="center">
  <a href="https://www.flowwall.ai/">
    <img src="https://www.flowwall.ai/og-image.png" alt="FlowWall AI — Visual AI Video Workflow Canvas, DetailX 4K/60fps Upscaling, and Hosted Remote MCP" width="100%" />
  </a>

  <h1>FlowWall AI MCP &amp; Active Agent Skills</h1>
  <p><strong>Official Remote MCP Server &amp; Production Agent Skills for Visual AI Video Workflows, Living LLM Canvases, DetailX 4K/60fps, Audio Studio, and Batch Content Production</strong></p>

  <p>
    <a href="https://github.com/flowwallai/flowwall-mcp/actions/workflows/ci.yml"><img src="https://github.com/flowwallai/flowwall-mcp/actions/workflows/ci.yml/badge.svg" alt="Validate Repository" /></a>
    <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-0.2.4-blue.svg" alt="Version 0.2.4" /></a>
    <a href="server.json"><img src="https://img.shields.io/badge/MCP-Streamable%20HTTP-7c3aed.svg" alt="MCP Streamable HTTP" /></a>
    <a href="#active-agent-skills-skills"><img src="https://img.shields.io/badge/Agent%20Skills-6%20Active-10b981.svg" alt="6 Active Agent Skills" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License" /></a>
  </p>

  <p>
    <a href="https://www.flowwall.ai/">Website</a> &middot;
    <a href="https://www.flowwall.ai/mcp">FlowWall MCP</a> &middot;
    <a href="https://www.flowwall.ai/developers">Developer API</a> &middot;
    <a href="https://www.flowwall.ai/detailx/4k-video-upscaler">DetailX 4K</a> &middot;
    <a href="https://www.flowwall.ai/doc/tutorial">Docs</a> &middot;
    <a href="https://www.flowwall.ai/llms.txt">llms.txt</a> &middot;
    <a href="https://www.flowwall.ai/pricing.md">pricing.md</a>
  </p>
</div>

---

## Overview

**FlowWall AI** ([flowwall.ai](https://www.flowwall.ai/)) is a node-based visual AI production platform unifying multimodal LLMs, image and video generation, speech synthesis, voice cloning, AI music, deterministic code animation, subtitles, **DetailX 4K/60fps** temporal upscaling, and multi-track compositing on one live DAG canvas.

This official repository provides:
1. **Hosted Remote MCP Server** (`https://www.flowwall.ai/api/mcp`) over Streamable HTTP with interactive OAuth 2.1 or scoped Bearer API keys (`fwk_...`).
2. **Six Active Agent Skills** following the open [`agentskills.io`](https://agentskills.io/) specification (`skills/`), compatible with **Claude Code**, **Antigravity**, **DeepSeek Harness**, **OpenAI Codex**, **Cursor**, **OpenClaw**, and `gh skill`.

---

## Quick Install

### Option A: Claude Code Plugin Marketplace (MCP + Skills + Auto-Update)

```text
/plugin marketplace add flowwallai/flowwall-mcp
/plugin install flowwall@flowwallai
```

> Enable **Auto-update** under `/plugin` -> **Marketplaces** -> `flowwallai` so Claude Code fetches new skill releases automatically and prompts `/reload-plugins`. See [clients/claude-code.md](clients/claude-code.md).

### Option B: `skills.sh` / GitHub CLI (Antigravity, Codex, Cursor, OpenClaw, Claude Code)

```bash
npx skills add flowwallai/flowwall-mcp
```

Or via GitHub CLI:

```bash
gh skill install flowwallai/flowwall-mcp
```

### Option C: Direct Remote MCP Connection

Point any Streamable HTTP MCP client to:

```text
https://www.flowwall.ai/api/mcp
```

> **Server-Hosted Activation**: Even without installing local skills, connected MCP clients can browse and load all six active skills directly from FlowWall's hosted server via `list_skills(category="mcp")`, `get_skill("mcp:flowwall-*")`, or built-in MCP prompts (`activate_workflow_skills`, `batch_video_factory`).

Client-specific guides:
[Claude Code](clients/claude-code.md) &middot;
[Antigravity](clients/antigravity.md) &middot;
[DeepSeek Harness](clients/deepseek-harness.md) &middot;
[OpenAI Codex](clients/codex.md) &middot;
[Cursor](clients/cursor.md) &middot;
[Cline (`llms-install.md`)](llms-install.md) &middot;
[OpenClaw](clients/openclaw.md)

---

## Active Agent Skills (`skills/`)

Unlike static prompt dumps, FlowWall skills use a **Thin-Shell + Live-Server** architecture: creative workflow rules, local preprocessing, and batch orchestration live locally, while live model catalogs, dynamic pricing (`estimate_run_cost`), reference limits, and model-specific prompt guides (`get_skill("system:*")`) are fetched from FlowWall MCP at runtime so workflows never go stale when new models ship.

| Skill | Core Responsibility | Built-In Local Helpers |
| :--- | :--- | :--- |
| [`flowwall-director-craft`](skills/flowwall-director-craft/SKILL.md) | 3-second hook pacing, global style/subject visual anchors, reference-aware incremental prompting, task-state model routing | &mdash; |
| [`flowwall-canvas-architect`](skills/flowwall-canvas-architect/SKILL.md) | Left-to-right column zoning, `text` prompt externalization, strict `@name` tokens, living 1-to-1 `llm` prompt-compiler workflows | &mdash; |
| [`flowwall-asset-bridge`](skills/flowwall-asset-bridge/SKILL.md) | Public URL import, local relay upload (no Auth header traps), non-destructive local compression/trimming (`ffprobe`/`ffmpeg`), source node wiring | [`relay_upload.py`](skills/flowwall-asset-bridge/scripts/relay_upload.py), [`media_prep.py`](skills/flowwall-asset-bridge/scripts/media_prep.py) |
| [`flowwall-audio-voice-studio`](skills/flowwall-audio-voice-studio/SKILL.md) | Hard 3-way audio routing (`tts` vs `music` vs dialogue-required `audio_generation`), top-level `voice` binding, voice design & compliant cloning, multi-track mixing | &mdash; |
| [`flowwall-hybrid-finishing`](skills/flowwall-hybrid-finishing/SKILL.md) | Dual-track delivery: **Track A** unattended cloud assets + local FFmpeg assembly vs **Track B** 0-credit code animation, subtitles, DetailX 4K/60fps, and canvas export | &mdash; |
| [`flowwall-batch-factory`](skills/flowwall-batch-factory/SKILL.md) | Template solidification vs explicit `share_prompts=False` lanes, pilot-first cost gates, chunked concurrency, crash-recoverable `batch-manifest.json` ledgers | [`validate_manifest.py`](skills/flowwall-batch-factory/scripts/validate_manifest.py) |

See [examples/ecommerce-batch-csv/](examples/ecommerce-batch-csv/README.md) for a complete CSV-to-video batch walkthrough.

---

## Architecture & Updates

- **Zero-Drift Live Queries**: Model availability, tiering, reference constraints, and credit estimates always come live from FlowWall MCP (`list_node_kinds`, `get_node_kind_details`, `get_recipe`, `list_skills`, `estimate_run_cost`).
- **Keeping Local Skills Updated**:
  - **Claude Code Plugin**: Turn on `autoUpdate` for `flowwallai`, then run `/reload-plugins` when notified.
  - **`skills.sh`**: Run `npx skills check` and `npx skills update`.
  - **GitHub CLI**: Run `gh skill update --dry-run` and `gh skill update --all`.
  - **Contributors / CI**: Bump versions uniformly via `python scripts/bump_version.py <X.Y.Z>` and verify with `python scripts/validate_repo.py`.

---

## Registry &amp; Ecosystem Compatibility

| Registry / Ecosystem | Manifest / Entry Point | Purpose |
| :--- | :--- | :--- |
| **Official MCP Registry** | [`server.json`](server.json) (`io.github.flowwallai/flowwall-mcp`) | Remote Streamable HTTP server discovery (`https://www.flowwall.ai/api/mcp`) |
| **Claude Code Plugin Marketplace** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) &amp; [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) | One-step install (`flowwall@flowwallai`) bundling remote MCP + all 6 skills + auto-update |
| **`skills.sh` / `gh skill` / `agentskills.io`** | [`skills/*/SKILL.md`](skills/) | Cross-agent skill installation (`npx skills add` / `gh skill install`) |
| **Glama** | [`glama.json`](glama.json) | Open-source MCP repository ownership verification |
| **Smithery** | [`smithery.yaml`](smithery.yaml) | Hosted remote HTTP catalog manifest &amp; optional API key schema |
| **Repo-Scoped MCP Config** | [`.mcp.json`](.mcp.json) | Drop-in project HTTP MCP declaration (`type: "http"`) |

---

## Repository Layout

```text
flowwall-mcp/
├── server.json                  # Official MCP Registry remote Streamable HTTP manifest
├── glama.json                   # Glama repository ownership verification
├── smithery.yaml                # Smithery remote HTTP catalog manifest
├── .mcp.json                    # Repo-scoped remote MCP declaration (type: "http")
├── llms-install.md              # Agent-driven setup instructions for Cline & MCP clients
├── assets/                      # Marketplace icon assets (400x400 PNG)
├── .claude-plugin/              # Claude Code plugin.json & marketplace.json
├── skills/                      # Six agentskills.io skills + zero-dependency stdlib helpers
├── clients/                     # Copy-ready setup guides for major AI coding agents
├── examples/                    # Sanitized end-to-end batch workflow examples
├── manifests/mcp-contract.json  # Public MCP tool & error-code contract snapshot
├── packages/                    # Reserved directory for future lightweight FlowWall CLI
├── scripts/                     # Offline repo validator, sanitizer, and SemVer sync tool
├── .gitattributes               # Normalized LF line endings across Windows & Linux CI
├── CHANGELOG.md                 # Keep a Changelog history & SemVer release notes
├── CONTRIBUTING.md              # Anti-drift rules, validation gates, and release workflow
└── SECURITY.md                  # Security reporting, OAuth/key hygiene, and relay safeguards
```

---

## Official Resources

- **Platform & Studio**: [flowwall.ai](https://www.flowwall.ai/) &middot; [Discover Workflows](https://www.flowwall.ai/flows/discover) &middot; [Voice Library](https://www.flowwall.ai/audio/library)
- **Developer & Agent Discovery**: [MCP Overview](https://www.flowwall.ai/mcp) &middot; [Developer Console](https://www.flowwall.ai/developers) &middot; [Documentation](https://www.flowwall.ai/doc/tutorial) &middot; [llms.txt](https://www.flowwall.ai/llms.txt) &middot; [Live Templates Feed](https://www.flowwall.ai/llms-templates.txt) &middot; [Live Pricing Summary](https://www.flowwall.ai/pricing.md)
- **Community**: [X (@flowwallai)](https://x.com/flowwallai) &middot; [Discord](https://discord.gg/qxdJY97khU) &middot; [YouTube](https://www.youtube.com/@flowwallai)

## Contributing &amp; Security

- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md) for the Thin-Shell + Live-Server design rules, sanitization gates, and release checklist.
- **Release History**: See [CHANGELOG.md](CHANGELOG.md) for SemVer milestones, and [packages/README.md](packages/README.md) for the reserved CLI roadmap.
- **Security**: Please report suspected vulnerabilities or credential concerns privately via [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
