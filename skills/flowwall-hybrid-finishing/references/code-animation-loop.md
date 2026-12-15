# Code Animation (`svg_animation`) Closed-Loop Craft

Author deterministic motion graphics (UI walkthroughs, data cards, animated titles, timers, route diagrams, logo reveals, transparent overlays) at **0 credits** by writing and validating programs directly via MCP.

---

## 1. Zero-Credit Authoring & Validation Loop

1. **Fetch the live manual**: Call `get_code_animation_guide(style)` (`ui` / `vlog` / `cinematic` / `kinetic` / `papercut` / `doodle` / `cartoon` / `infographic` / `hud` / `free`).
2. **Respect node controls**: If the `svg_animation` node specifies `aspect`, `duration`, or `animationTransparent`, your `const META = {...}` MUST match those dimensions/duration, and `META.bg` MUST be `"transparent"` when transparency is enabled or when exporting overlays.
3. **Submit via `write_animation_code`**:
   - Must start with `// @code-animation v2`, followed by `META`, `PLAN`, and `function render(ctx, t)`.
   - The server executes a **sandboxed frame-by-frame trial** before saving. If `problems` are returned, nothing was written — fix the exact flagged lines and re-submit.
   - Pass a clear `instruction` capturing the full creative brief implemented by this version.
4. **Surgical edits (`0 credits`)**:
   - Call `read_node_output(flow_id, node_id, section="text")` for the full un-truncated source code and `version`, or `section="animation_plan"` for the frame timing table.
   - Apply targeted replacements with `patch_animation_code(flow_id, node_id, expected_version, edits=[{"before": ..., "after": ...}])`.

---

## 2. Real-Media Slot Bindings (`animation_media`)

To animate real images or videos *together* with programmatic cards, labels, or transitions:
1. Connect image nodes to `referenceImages` and video nodes to `mediaVideos`.
2. Inspect pinned version IDs with `inspect_nodes(..., include=["versions"])`.
3. Auto-bound slots appear as `img1..` / `vid1..` (or configure explicit slots via `update_nodes(..., animation_media=[...])`):
   - `render_mode="baked"`: Images drawn directly via `drawMedia`.
   - `render_mode="video"`: Videos placed via `placeVideo` with transparent `META.bg`, composited with original audio on export.
   - `render_mode="composition"`: Reserves editable child media tracks via `withMedia(...)` so `composition` imports them as separate editable clips parented to the transparent graphics layer (`parent_clip_id`).

---

## 3. Export Before Downstream Use

- Writing animation code previews immediately on the canvas, **but is not a video file yet**.
- Before wiring an `svg_animation` into a `composition` sequence (`code_animation_title_card`) or overlay (`set_composition_overlay`), call `export_video(flow_id, svg_node_id)` and verify completion via `get_export_status`.
- After patching animation code later, re-run `export_video` on the animation node so downstream consumers do not use stale video exports.
