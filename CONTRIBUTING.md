# Contributing to `flowwallai/flowwall-mcp`

Thank you for helping improve FlowWall AI's remote MCP manifests and active Agent Skills.

## Core Design Principle: Thin-Shell + Live-Server

Skills in this repository follow a **Thin-Shell + Live-Server** architecture:

- **What belongs in `skills/`**: Creative workflow structure, visual canvas zoning discipline, audio routing boundaries, local media preprocessing helpers, and durable batch orchestration.
- **What must come live from FlowWall MCP at runtime**: Enabled model catalogs, task tiers, reference limits, live pricing (`estimate_run_cost`), and model-specific prompt specifications (`list_skills` / `get_skill`).

Do not embed static snapshots that will drift between FlowWall platform releases.

## Mandatory Pull Request Rules

Before opening a pull request, make sure your changes satisfy every check enforced by `scripts/validate_repo.py`:

1. **100% Original Authorship**: Author every skill, reference doc, and script originally for controlling FlowWall MCP cleanly.
2. **Public Sanitization & Zero Hardcoded Prices**:
   - Never hardcode positive credit counts (only `0 credits` is allowed for structurally free operations). Always instruct agents to call `estimate_run_cost` or `estimate_template_cost`.
   - Never include internal upstream aliases, internal infrastructure addresses, local workstation paths, or personal developer handles.
3. **Exact MCP Tool Parity**: Only backtick MCP tool names and error codes present in [manifests/mcp-contract.json](manifests/mcp-contract.json).
4. **Agent Skills Spec Compliance**:
   - Keep each `SKILL.md` focused and strictly under 500 lines.
   - Match YAML frontmatter `name` to its parent folder name under `skills/`.
   - Keep `metadata.version` synchronized with [VERSION](VERSION).
5. **Zero External Dependencies in Skill Scripts**: Keep helper scripts under `skills/*/scripts/` limited to the Python 3 standard library so any agent runtime can execute them without installing extra packages.

## Local Verification

Run both repository gates locally before committing:

```bash
python scripts/validate_repo.py
python scripts/bump_version.py --check
```

If you modified helper scripts under `skills/*/scripts/`, run their `--help` checks and smoke tests against sample inputs as well.

## Release Workflow (Maintainers)

1. Update [manifests/mcp-contract.json](manifests/mcp-contract.json) whenever public FlowWall MCP tools or documented error codes change.
2. Bump all 12 synchronized version targets (including `VERSION`, `server.json`, `.claude-plugin/*.json`, `manifests/mcp-contract.json`, and all `skills/*/SKILL.md` files) with a single command:
   ```bash
   python scripts/bump_version.py <X.Y.Z>
   ```
3. Document notable changes under the new version heading in [CHANGELOG.md](CHANGELOG.md).
4. Run `python scripts/validate_repo.py` and `python scripts/bump_version.py --check` and verify zero errors.
5. Commit on `main`, create annotated tag `v<X.Y.Z>`, push both `main` and the tag, and publish a GitHub Release so Claude Code Marketplace (`autoUpdate`), `skills.sh` (`npx skills update`), and `gh skill update` pick up the new version.
