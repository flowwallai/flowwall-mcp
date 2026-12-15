# Changelog

All notable changes to `flowwallai/flowwall-mcp` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-15

### Added
- Multi-registry manifests for remote Streamable HTTP MCP discovery:
  - Official MCP Registry (`server.json`)
  - Claude Code Plugin & Marketplace (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.mcp.json`)
  - Glama (`glama.json`) and Smithery (`smithery.yaml`)
- Six original, active Agent Skills following the `agentskills.io` specification under `skills/`:
  - `flowwall-director-craft` (creative treatment, global visual anchors, reference-aware incremental prompting, task-state model routing)
  - `flowwall-canvas-architect` (visual canvas zoning, prompt externalization, living 1-to-1 LLM brain topologies)
  - `flowwall-asset-bridge` (3-route ingestion, proactive non-destructive local media prep, model validation, `@name` source nodes)
  - `flowwall-audio-voice-studio` (3-way audio routing boundaries, top-level voice binding, compliant design/cloning, multi-track mixing)
  - `flowwall-hybrid-finishing` (Track A unattended local FFmpeg assembly vs Track B in-canvas code animation, subtitles, DetailX 4K/60fps, and export)
  - `flowwall-batch-factory` (template vs explicit-lane scaling, pilot cost gate, durable `batch-manifest.json` recovery, concurrency-safe chunking)
- Zero-dependency Python 3 standard-library helpers (`relay_upload.py`, `media_prep.py`, `validate_manifest.py`) plus repository validators and version synchronization (`scripts/validate_repo.py`, `scripts/bump_version.py`).
- Public MCP tool contract snapshot (`manifests/mcp-contract.json`), client setup guides (`clients/`), and a sanitized e-commerce batch CSV walkthrough (`examples/ecommerce-batch-csv/`).
