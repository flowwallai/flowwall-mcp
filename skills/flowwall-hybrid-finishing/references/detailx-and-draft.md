# DetailX & Draft-to-Final Delivery Reference

Query `get_node_kind_details("video_upscale")`, `get_recipe("video_upscale_delivery")`, and `get_recipe("seedance_draft_to_final")` for live model IDs, controls, and credit estimates before running.

---

## Path 1: Draft -> Final (`seedance_draft_source_result_id`)

Best when iterating motion on flagship video models without burning full high-resolution credits on rejected takes (check live enabled models via `list_node_kinds` and `get_recipe("seedance_draft_to_final")`):

1. **Draft stage**:
   - On `seedance_2_5` (7-day draft -> `1080P` or native `4K`): configure `controls={"seedanceDraft": "on", "resolution": "480P", "detailxEnabled": "off", ...}` (avoid combining `seedanceDraft="on"` with `detailxEnabled="on"` or `longVideo`).
   - On `kling_4_5_preview` (14-day draft -> `1080P`): configure `controls={"resolution": "480P", "detailxEnabled": "off", ...}` (native 480P automatically creates a 14-day upgradeable draft).
2. Estimate with `estimate_run_cost` and run the draft.
3. Inspect `get_run_status` (or `inspect_nodes(include=["versions"])`) to capture `generation_result_id` and confirm `seedance_draft_can_finalize == true`.
4. After user approval, call `estimate_run_cost(..., seedance_draft_source_result_id=<id>, seedance_draft_resolution_tier="1080P"|"4K")`, then `run_nodes(..., scope="current", seedance_draft_source_result_id=<id>, seedance_draft_resolution_tier="1080P"|"4K")` (use `"1080P"` for `kling_4_5_preview`).

---

## Path 2: Native HD/4K vs. Built-In DetailX (Primary Cost-Saving HD Route)

- Check `resolution_options_by_control` in `get_node_kind_details("video", <model>)`.
- **Built-In DetailX for cost-sensitive HD/2K/4K**: Pass `controls={"detailxEnabled": "on", "detailxQuality": "standard", "resolution": "1K"|"2K"}` — this runs two-stage generation + DetailX super-resolution/48fps and is routinely **substantially cheaper than native 720P/1080P** across major video models (compare live quotes with `estimate_run_cost`). Switch `detailxQuality` to `"high"` when maximum texture fidelity matters more than budget.
- **Native 4K**: Pass `controls={"resolution": "4K", "detailxEnabled": "off"}` explicitly so built-in enhancement does not override native 4K routing. Best for clean flagship renders after draft approval.

---

## Path 3: Standalone Video Enhancement (`upscale_video` vs. Canvas `video_upscale`)

Run ONLY on approved clips or final assembled shots — never on unreviewed drafts.

- **Continuing a direct `generate_video` session or upscaling one standalone video**: Call `upscale_video(generation_id=...)` or `upscale_video(video_url=...)` directly (same `model` / `resolution` / `frame_rate` / toggle options below), then poll `get_generation_status`. The output saves directly into the user's website Images/Videos page session (reusing the source video's session) without creating a throwaway canvas.
- **Multi-shot or reusable pipelines**: Wire the source node into a canvas `video_upscale` node, call `estimate_run_cost`, then `run_nodes`.

| DetailX Mode (`list_node_kinds` -> `video_upscale`) | Best For | Key Input & Control Guardrails |
| :--- | :--- | :--- |
| **DetailX Plus** (`detailx_plus`) | High-speed, cost-efficient mobile `720P`/`1080P` (up to `4K`) batches & low-bitrate input recovery | Supports light correction and pixel stability (`lightCorrect`, `flowSmooth`; no `detailEnhance` or `trajectorySmooth`). |
| **DetailX Professional** (`sr_frame_interpolation`, default) | Full-control `720P–4K` texture, skin, hair, and high-motion refinement | Supports all enhancement controls (`detailEnhance`, `lightCorrect`, `flowSmooth`, `trajectorySmooth`). |
| **DetailX Cinema** (`detailx_cinema`) | Feature-film `4K–12K` (`4K/6K/8K/10K/12K`) depth-of-field & cinematic texture preservation | **Requires `>=1080P` (`1K`) source video** — lower-res sources are rejected. Always call `estimate_run_cost` first, especially above 4K. |
| **Frame Interpolation** (`frame_interpolation`) | Smoother motion (`24->60fps`) when existing spatial detail is already sharp | Much cheaper than full super-resolution; skips upscaling. |

### Resolution & Frame-Rate Baseline
- **Resolution**: Unless the user specifies otherwise, match source fidelity — upscale `<=480P` inputs to `1K` (`1080P`) to prevent over-hallucinated artifacts; upscale `>=720P` inputs to `4K` when high-res delivery is requested.
- **Frame Rate**: Default to `frameRate="60fps"` for smooth live-action, product, and fluid 3D motion — **EXCEPT** for **2D anime, hand-drawn illustration, stop-motion/papercraft, or theatrical cinema masters** (`detailx_cinema`), where you should explicitly set `frameRate="24fps"` or `-1` (keep original cadence) so stylized motion isn't over-smoothed into interpolation artifacts.
