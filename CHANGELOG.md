# Changelog

All notable changes to `flowwallai/flowwall-mcp` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.4] - 2026-12-30

### Added & Changed
- **5-stage canvas `llm` workflow decomposition, 0.1s dynamic storyboard pacing, and downstream-aware prompt compilation**: Updated `flowwall-canvas-architect` (`SKILL.md` and `references/llm-living-workflows.md`) to match FlowWall's 5-stage canvas `llm` skill catalog (`story_script` -> `storyboard` -> `directing` -> `analysis` -> `prompt_compile`, 19 skills total), where genre storyboard and directing skills enforce 0.1s dynamic pacing (no mechanical equal-length cuts) and unified prompt compilers (`VideoPromptCompile`, `ImagePromptCompile`, `AudioPromptCompile`) automatically inspect wired downstream models/modes 1–2 hops ahead at runtime.
- **Field-tested living-workflow ergonomics & inspection gates**: Added stage-first slot sizing guidance for dense multi-shot stories (run storyboard first, align compiler slots and video units to natural 3–6 cut / 5–12s scene boundaries), derived text slot layout hygiene (pre-wire named slots on dense multi-row canvases or call `arrange_canvas` after 0-slot auto-creation), fast LLM tiering and wave pacing, and expanded Pattern 5's mandatory 5-point output inspection gate before triggering downstream media generation.

## [0.2.3] - 2026-12-29

### Added
- **Multi-slot LLM derived text outputs (`export` port + `controls.llmAutoTextNodes`)**: Updated `flowwall-canvas-architect` (`SKILL.md`, `references/llm-living-workflows.md`, and `references/canvas-invariants.md`) and `manifests/mcp-contract.json` (`llm_text_export_limit`) for single-LLM multi-slot workflows. A single `llm` node can now output up to 10 standalone derived `text` nodes via `source_handle="export"` (binding pre-created named `text` nodes, auto-inserting derived `text` nodes when targeting downstream `prompt` handles, or auto-creating them on first run when 0 slots exist), automatically applying content-fitted card sizing and non-overlapping sibling layout (1–3 stacked in one column, 4–10 packed in a tidy multi-column grid avoiding obstacles), exposing `derived_text_nodes` / `export_source` across `get_canvas`, `inspect_nodes`, `get_run_status`, and `read_node_output`, and keeping `llm.output` available for direct 1-to-1 text wiring.

## [0.2.2] - 2026-12-29

### Added
- **Content-adaptive `text` node auto-sizing & explicit `text`/`llm` card resizing**: Added optional `width`/`height` to `add_nodes` and `width`/`height`/`auto_size` to `update_nodes` (`text`: `220..960 x 150..960`, `llm`: `320..960 x 256..1040`), registered `invalid_node_size` in `manifests/mcp-contract.json`, and updated `flowwall-canvas-architect` (`SKILL.md` and `references/canvas-invariants.md`). Newly created or lengthened `text` nodes now auto-fit to their content (keeping prompts readable within 1–2 pages) while automatically reflowing batches or shifting neighboring/connected nodes and group frames to preserve clean canvas spacing.

## [0.2.1] - 2026-12-29

### Added
- **Turn-scoped live canvas session keepalive & explicit `finish_canvas_session` handoff**: Registered `finish_canvas_session` in `manifests/mcp-contract.json` (66 tools) and updated `flowwall-canvas-architect` (`SKILL.md` and `references/canvas-invariants.md`) so the private-canvas live MCP presence stays active across reads, planning, auxiliary lookups, and `get_canvas_preview` throughout the turn, and cleanly exits immediately (0 credits, no chat card) when the agent calls `finish_canvas_session(flow_id)` right before its final reply.

## [0.2.0] - 2026-12-28

### Added
- **Direct text & document ingestion into editable canvas `text` nodes**: Updated `flowwall-asset-bridge` (`SKILL.md` and `scripts/relay_upload.py`) so common text and document files (`.txt`, `.md`, `.docx`, `.pdf`, `.srt`, `.vtt`, `.json`, `.csv`, `.yaml`, `.html`, `.rtf`, `.xlsx`, `.pptx`, `.odt`, `.epub`, and source code files) can be uploaded via `request_asset_upload` + `confirm_asset_upload(flow_id=...)`, imported from direct public HTTPS URLs via `import_asset(url, flow_id=...)`, or picked via `open_upload_panel(accept="text", flow_id=...)` to convert directly into editable canvas `text` nodes (or return a staged `flowwall-text://...` URL for `add_nodes(kind="text", asset_url=...)` without polluting the media asset library).

## [0.1.9] - 2026-12-25

### Added
- **Live private-canvas choreography, proactive shortcut link, mutual exclusion & user Stop contract**: Updated `flowwall-canvas-architect` (`SKILL.md` and `references/canvas-invariants.md`) and `manifests/mcp-contract.json` (`user_stopped_mcp_session`, `builtin_agent_busy`) with proactive one-line `canvas_url` shortcut sharing when operating a private canvas, upstream-to-downstream node/edge ordering rules for live simulated Agent cursor choreography, viewport-anchored multi-node auto-layout (`x`/`y` omitted on batches), `get_canvas_preview` handoff lock release, built-in FlowAgent mutual exclusion handling, and immediate halt behavior when the user clicks **Stop** on the canvas.

## [0.1.8] - 2026-12-22

### Added
- **Anti-clutter composition, framing-density routing & cross-medium visual style lookup**: Updated `flowwall-director-craft` (`SKILL.md` and `references/model-routing-by-stage.md`) with 1-hop proactive lookup for `ref:multi-style-art-direction`, `pack:contemporary-visual-style-matrix`, `ref:image-prompt-doctor`, and `ref:cover-designer` alongside `system:GPTImagePromptOptimization`, framing-matched `complexity` guidance (`low` for minimal/negative-space, `medium` for full-frame anime and environmental portraits, `high` for dense layouts), and preview-rendition / optional quality-tier step-up guidance when a user questions image sharpness.

## [0.1.7] - 2026-12-20

### Changed
- **Server-aligned anti-burst pacing, staggered batch chunking, and sparse polling guidance**: Updated `flowwall-batch-factory` (`SKILL.md`) and `flowwall-asset-bridge` (`SKILL.md`) to align with FlowWall MCP's server-side GCRA burst pacing, pending-plus-processing in-flight caps, staggered intra-run wave dispatch, and 3-second status polling cache — forbidding multi-call parallel bursts in one turn, packing 4–6 lanes into a single `run_nodes(scope="selected")` call with ~2s inter-chunk pauses, spacing sequential `import_asset` calls, and polling `get_run_status` sparsely (~8–10s for images/audio, ~15–30s for video).

## [0.1.6] - 2026-12-20

### Added
- **Direct `upscale_video` MCP tool & contract parity**: Registered `upscale_video` in `manifests/mcp-contract.json` and updated `flowwall-hybrid-finishing` (`SKILL.md` and `references/detailx-and-draft.md`) so single-clip DetailX upscaling and frame interpolation can continue directly inside the website Images/Videos page session (`upscale_video` + `get_generation_status`) without creating a throwaway canvas, reserving canvas `video_upscale` nodes for multi-shot and reusable pipelines.
- **Whole-group movement guidance**: Updated `flowwall-canvas-architect` (`SKILL.md` and `references/canvas-invariants.md`) to move grouped canvas sections directly by their group node ID via `move_nodes` / `update_nodes` (automatically translating all member nodes together) rather than moving individual member nodes one by one.

## [0.1.5] - 2026-12-17

### Added
- **Kling 4.5 first/last-frame & matched keyframe-pair routing**: Updated `flowwall-director-craft` (`SKILL.md` and `references/model-routing-by-stage.md`) with explicit two-track video reference routing separating multi-reference models from first/last-frame-first `kling_4_5_preview`, adding 1-hop server craft lookups for `ref:kling45-first-last-frame-studio` (7 transition choreography patterns, boundary-frame relay, and 480P->1080P draft-to-final), `ref:first-last-frame-storyboard-images` (approved start-frame to end-frame derivation & 3x3 camera control sheets), and `system:Kling45ActionTensionOptimization` / `ref:kling45-action-tension` / `pack:kling45-action-tension-playbooks`.

## [0.1.4] - 2026-12-16

### Added
- **Live-filtered Scenario × Cost × Moderation model routing**: Updated `flowwall-director-craft/references/model-routing-by-stage.md` to consume real-time `list_node_kinds().routing_recommendations` (automatically excluding disabled/retired models and promoting live fallbacks), benchmark native video costs at standard `720P`/`768P` (never `480P`), proactively recommend DetailX mode (`detailxEnabled="on"` + `detailxQuality="standard"`) for cost-sensitive HD/2K delivery, and route animation, cost-sensitive ads, image ideation vs. editing, and relaxed-moderation fallbacks dynamically.
- **Kling 4.5 Preview 14-day draft-to-1080P & DetailX standard-vs-high guide**: Updated `flowwall-hybrid-finishing/references/detailx-and-draft.md` to document both Seedance 2.5 (7-day draft -> `1080P`/`4K`) and Kling 4.5 Preview (native `480P` 14-day draft -> `1080P`) via `seedance_draft_source_result_id`, plus the cost-saving built-in DetailX route.

## [0.1.3] - 2026-12-16

### Added
- **In-site `ref:*` sensory-tool mapping for external MCP/CLI agents**: Added an explicit adaptation table in `flowwall-director-craft` mapping in-site helpers (`watch_video`, `measure_media`, `listen`, `look_at`, `grab_frame`, `split_by_cuts`, `check_production`, `check_clear_area`, `build_cut_subtitles`) to MCP tools and local `ffmpeg`/`ffprobe` equivalents, plus added `system:Kling40PromptOptimization` and `system:Wan30HappyWanPromptOptimization` to the proactive video lookup table.
- **2D / stop-motion / cinema DetailX frame-rate guardrail**: Updated `flowwall-hybrid-finishing/references/detailx-and-draft.md` to preserve `frameRate="24fps"` or `-1` on stylized 2D animation, stop-motion, and cinema masters instead of forcing `60fps` interpolation.

## [0.1.2] - 2026-12-16

### Added
- **Full-scenario proactive domain craft & storyboard/script routing**: Added a scenario lookup table in `flowwall-director-craft` plus targeted craft references in `flowwall-audio-voice-studio` (`ref:voiceover-direction`, `ref:voice-clone-workflow`, `ref:asmr-ambient-audio`, `system:VideoAnalysis`) and `flowwall-hybrid-finishing` (`ref:short-film-qc-repair`) so MCP agents proactively discover and load server-hosted `system:*`, `ref:*`, and `pack:*` skills for scripts, storyboards, video breakdowns/remakes, character sheets, ads/TVC, short drama, UGC, explainers, MV, posters/e-commerce, audio direction, and film QC.

### Changed
- **GitHub-native CLI install references**: Updated `packages/README.md` to install `@flowwall/cli` directly from `github:flowwallai/flowwall-cli` and GitHub Releases tarballs without requiring npmjs publishing.

## [0.1.1] - 2026-12-15

### Changed
- **Dual-mode MCP & local execution**: Annotated all skill `references/*.md` links with their MCP `get_skill("mcp:<skill>/<ref>")` IDs and made local `scripts/*.py` helpers optional shortcuts alongside native HTTP / `ffprobe` / `ffmpeg` / JSON instructions so server-hosted MCP sessions work cleanly without local installation.
- **Removed redundant legacy double-loading**: Removed `guide:editing` and `guide:animation` calls from `flowwall-hybrid-finishing` in favor of live MCP tool metadata and this repository's focused references.
- **Cross-skill deduplication**: Consolidated `@name` naming rules in `flowwall-canvas-architect` and shortened repetitive boilerplate across all six `SKILL.md` files.
- **Contract parity**: Included `activate_workflow_skills` and `batch_video_factory` in `manifests/mcp-contract.json` (6 prompts total).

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
