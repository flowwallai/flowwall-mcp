---
name: flowwall-hybrid-finishing
description: Finish FlowWall AI productions via Dual-Track delivery — choosing between Track A (cloud high-fidelity video, DetailX 4K/60fps, and audio assets assembled headlessly with local FFmpeg) and Track B (0-credit programmable code animation, dynamic subtitle styles, atomic multi-track canvas editing, and browser-assisted export). Use when upscaling, finalizing Seedance drafts, authoring svg_animation, editing timelines, adding subtitles, or rendering final video files. Do NOT use for upstream visual storyboarding (flowwall-director-craft) or multi-SKU batch scheduling (pair with flowwall-batch-factory).
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp); optional local ffmpeg/ffprobe for Track A unattended assembly
metadata:
  author: flowwallai
  version: "0.1.7"
---

# FlowWall Hybrid Finishing

Choose the finishing path that fits your delivery constraint: **local unattended speed** vs. **in-canvas visual reusability**.

## When to Use vs. When NOT to Use

- **Use this skill** for DetailX 4K/60fps enhancement, Seedance draft finalization, `svg_animation` code animation authoring, SRT/style subtitles, `composition` timeline edits/overlays, local FFmpeg assembly, and video exports.
- **Do NOT use this skill** for upstream prompt/anchor creation (`flowwall-director-craft`) or multi-row batch ledger management (`flowwall-batch-factory`).

## Live Server Knowledge & Updates

1. Query live `get_node_kind_details("video_upscale")`, `get_recipe("video_upscale_delivery")`, `get_code_animation_guide()`, `list_subtitle_styles()`, and `estimate_run_cost` before rendering; load `get_skill("ref:short-film-qc-repair")` when running delivery quality checks or minimal clip repairs.
2. *(Local installs only)* If an MCP response announces a newer `recommended_skills_version` than `0.1.7`, finish your turn and ask before updating local skills.

---

## 1. Dual-Track Finishing Decision Tree (Critical Architecture Choice)

FlowWall MCP runs `composition`, `video_clip`, and `svg_animation` video exports through a **browser-local export lease** (`awaiting_local_export` + `local_export_url`) unless already cached fresh. Pick the track that matches the user's goal:

### Track A — Cloud Assets + Unattended Local FFmpeg Assembly *(Default for CLI/Batch Delivery)*
Use FlowWall cloud nodes strictly for high-value AI production that local hardware cannot reproduce — video clips, DetailX 4K/60fps upscaling (`video_upscale`), Seedance draft-to-final native 4K, ElevenLabs voiceover/music, and downloadable motion/graphic assets — then assemble locally:
1. Run all cloud generation and DetailX enhancement nodes to completion via `run_nodes` + `get_run_status` (100% server-side headless).
2. Download finished `output_url` files locally into `.flowwall-tmp/assets/`.
3. Execute **local FFmpeg** for deterministic concatenation, exact trim/speed cuts, audio loudness normalization + BGM ducking, SRT/ASS subtitle burn-in, local title/watermark overlays, and multi-aspect exports — **100% unattended with zero browser wait**.

### Track B — In-Canvas Reusable Editing & Visual Export *(Use for Browser Refinements & Templates)*
Keep the final timeline inside a FlowWall `composition` node whenever the user wants to tweak clips in the browser UI, share an editable canvas, or publish the full finishing pipeline as a reusable Flow template:
1. Author `svg_animation` motion graphics (`0 credits`), SRT/styles on `subtitle`, and atomic timeline/overlay edits on `composition`.
2. Call `preview_video_edit` (`0 credits`) to inspect temporary preview playback.
3. Call `export_video(flow_id, node_id)` ONCE and poll `get_export_status(flow_id, node_id, run_id=...)` — never re-submit while `still_rendering`. Share `local_export_url` in text-only hosts so the user can trigger or switch the local export in their browser.

---

## 2. Clarity & Frame-Rate Upgrade Rules

- **Never mistake `upscale_image` for an automated tool**: `upscale_image` only returns a website form `open_url` (`awaiting_user_confirmation`, `0 credits`). For automated pipelines, use high-res `image` models or DetailX (`upscale_video` / `video_upscale`).
- **Match upgrade method to source state** (see [references/detailx-and-draft.md](references/detailx-and-draft.md), MCP: `get_skill("mcp:flowwall-hybrid-finishing/detailx-and-draft")`):
  - **Approved draft video (`seedanceDraft`)** -> finalize via `seedance_draft_source_result_id` (`1080P` or native `4K`).
  - **New video requiring one-step enhancement** -> set `detailxEnabled="on"` on supporting video models.
  - **Single clip from `generate_video` or uploaded footage (no canvas needed)** -> call `upscale_video(generation_id=...)` or `upscale_video(video_url=...)` directly and poll `get_generation_status`; the enhanced clip stays in the same website Images/Videos page session without creating a throwaway canvas.
  - **Existing footage inside a multi-shot / reusable workflow** -> wire into a canvas `video_upscale` node (DetailX Plus / Professional / Cinema, or `frame_interpolation` when clarity is already crisp); match target resolution to source (`<=480P` -> `1K`, `>=720P` -> `4K`) and default to `60fps` (`24fps`/`-1` for 2D anime or cinema). Always call `estimate_run_cost` before running canvas DetailX.

---

## 3. Code Animation, Subtitles & Atomic Canvas Editing (Track B)

1. **0-Credit Programmable Motion Graphics (`svg_animation`)**:
   - Call `get_code_animation_guide(style)` -> write full `// @code-animation v2` code -> submit via `write_animation_code(flow_id, node_id, code, instruction=...)` (`0 credits`, automatically verified frame-by-frame in a sandboxed runtime; any issue rejects cleanly without mutating the canvas).
   - For small wording or timing edits, read current state with `read_node_output` (`section="text"` or `"animation_plan"`) and apply atomic edits via `patch_animation_code(expected_version=...)` (`0 credits`).
   - Always `export_video` an `svg_animation` node before feeding its output into a `composition` sequence or overlay ([references/code-animation-loop.md](references/code-animation-loop.md), MCP: `get_skill("mcp:flowwall-hybrid-finishing/code-animation-loop")`).
2. **Subtitles (`subtitle`)**:
   - Spoken dialogue -> wire audio/video into `subtitle` and run speech recognition; fix wording typos without shifting timestamps using `update_nodes(..., subtitle_cues=...)`.
   - Known titles, hooks, lyrics, or silent videos -> write standard SRT directly in a connected `text` node wired to `subtitle` (`0 credits`, exact timing).
   - Customize styling via `list_subtitle_styles` and `save_subtitle_style(apply_to_node_id=...)` — never manually fabricate `subtitleStyleSpec`.
3. **Atomic Multi-Track Edits (`composition`)**:
   - Always inspect first via `get_edit_project(flow_id)` (or `inspect_nodes(..., include=["timeline"])`) to read exact `clip_id`, `track_id`, and `revision`.
   - Mutate via `apply_video_edit(flow_id, work_id, expected_revision, request_id, edit)` (keeping the same `request_id` on retry).
   - Clips on one audio track play sequentially — move concurrent BGM onto `track_id: "new"` and duck its volume.
   - Use `set_composition_overlay` for logos, watermarks, transparent animations, or picture-in-picture (max 3 overlay layers, max 2 concurrent overlay videos).

## References

- [references/detailx-and-draft.md](references/detailx-and-draft.md) (MCP: `get_skill("mcp:flowwall-hybrid-finishing/detailx-and-draft")`) — Native 4K, built-in DetailX, standalone DetailX Plus/Pro/Cinema tiers, and draft-to-final rules.
- [references/code-animation-loop.md](references/code-animation-loop.md) (MCP: `get_skill("mcp:flowwall-hybrid-finishing/code-animation-loop")`) — `svg_animation` authoring, real-media slot bindings, and patch/export loop.
- [references/editing-and-export.md](references/editing-and-export.md) (MCP: `get_skill("mcp:flowwall-hybrid-finishing/editing-and-export")`) — Track A FFmpeg recipe patterns + Track B `apply_video_edit` / `export_video` state machine.
