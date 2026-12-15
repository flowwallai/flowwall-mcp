# Reserved Packages Directory

This directory is reserved for the upcoming lightweight FlowWall CLI package (for example `packages/cli/`, distributed as `@flowwall/cli` or `flowwall-cli`).

## Graduation Path from Skill Scripts

Today, the repository ships zero-dependency Python 3 standard-library scripts directly inside skills (`skills/flowwall-asset-bridge/scripts/relay_upload.py`, `skills/flowwall-asset-bridge/scripts/media_prep.py`, and `skills/flowwall-batch-factory/scripts/validate_manifest.py`) so every agent host can execute them without package installation.

When a formal CLI package is introduced under `packages/cli/`:
1. Shared relay upload, local media preprocessing, batch ledger management, and public REST API (`/v1/*`) orchestration logic will live in `packages/cli/`.
2. Skill instructions under `skills/*/SKILL.md` can be updated cleanly to invoke the CLI without changing directory layouts or breaking `skills.sh`, `gh skill`, or Claude Code Plugin Marketplace discovery.
