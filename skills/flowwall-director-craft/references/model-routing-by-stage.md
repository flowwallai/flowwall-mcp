# Task-State Model Routing Guide

Always treat `list_node_kinds` and `get_node_kind_details` as the single source of truth for currently enabled model IDs, tiers, reference limits, and credit estimates (`credits_estimate`). Never memorize prices or static numeric caps — query them live.

---

## State 1: Exploration & Cost-Controlled Prototyping (`draft`)

- **Goal**: Validate visual direction, composition, or motion rhythm before committing full production credits.
- **Image exploration**: Filter `list_node_kinds` image models with `tier="draft"` (or fast standard defaults) at base resolution and `count="1"`. Do NOT prototype prompts on `premium` models.
- **Video exploration**:
  - For models supporting low-cost draft preview (check `controls` for `seedanceDraft` in `get_node_kind_details`), run a draft preview first (`seedanceDraft="on"`, `detailxEnabled="off"`, draft resolution), review motion with the user, and finalize only approved takes to `1080P` or native `4K` via `seedance_draft_source_result_id` (check `get_recipe("seedance_draft_to_final")`).
  - Otherwise select `tier="draft"` video options for timing checks and run **1 clip** before scaling a full storyboard.
- **New-account OAuth free trials**: When `explore_flowwall` or `list_node_kinds` returns `free_trials.eligible == true`, configure trial nodes within the exact rules returned in `free_trials.buckets` (so testing costs `0 credits`). If authenticated via API key (`api_key_auth_excluded`) or encountering `premium_membership_required`, inform the user directly without inventing workarounds.

---

## State 2: Precision Image Generation & Special Output Formats

Match the image task to live `best_for` / `avoid_when` metadata:

| Task Need | Selection Rule (Verify Live via `get_node_kind_details("image", model)`) | Key Controls & Pitfalls |
| :--- | :--- | :--- |
| **General stills & simple edits** (restyle, new background, single object add/remove) | Default `standard` workhorse (faster, lower cost per take) | Wire original image into `referenceImages` when editing. |
| **Fine/complex edits** (preserve exact face/logo/small text, multi-point local fixes, composite scenes) | Precision edit variant (`best_for` fine edits) | Set `quality="high"` when available; keep source wired. |
| **Transparent cutouts / stickers / alpha overlays** | Models whose `controls` include `transparentBackground` | Set `transparentBackground="on"` AND `outputFormat="png"` (or `webp` where supported). |
| **Native 9-frame animated GIFs** (stickers, badges, short loops) | Check `controls.outputFormat` options for `"gif"` | Set `outputFormat="gif"`; keep `transparentBackground="off"` and single image count; follow `get_recipe("gif_animation")`. |
| **Dense small typography / extreme aspect ratios / ultra-high native resolution** | Inspect `aspect` options and max `resolution` across `standard`/`premium` models | Match target aspect natively instead of upscaling poor framing later. |
| **Stylized illustration / artistic direction** | Artistic/stylized models where `prompt_style` notes tag/phrase syntax | Read `prompt_style` carefully — phrase-based models reject conversational prose instructions. |

---

## State 3: Video Mode & Duration Matrix

Inspect `feature_modes`, `duration_seconds`, and `reference_limits` in `get_node_kind_details("video", model)` before wiring:

- **Ultra-short hooks (1–3s)** vs **standard multimodal shots (4–30s)** vs **extended single-take narratives (up to 45s or `longVideo` 30–180s)**: Pick the model whose native `duration_seconds` and `feature_modes` span the shot without forcing unnecessary cuts.
- **Modifying existing footage (`videoEdit`)**: Select a model supporting `feature_mode="videoEdit"` and wire source footage to its `video` handle. Aspect ratio and duration lock to the source clip; describe ONLY the requested changes using `@source`.
- **Extending a shot (`videoExtend`)**: Select a model supporting `feature_mode="videoExtend"` and describe the continuation motion from `@source`.
- **When NOT to use a video model**: Plain trimming, cropping, speed ramps, concatenation, overlay placement, and subtitle burn-in are **deterministic editing**, not video generation — route them to `flowwall-hybrid-finishing` (canvas `video_clip` / `composition` or local FFmpeg).

---

## State 4: Canvas Multimodal LLM Selection

Canvas `llm` nodes act as prompt compilers, script writers, and media analyzers:

- **Video/Audio inspection inside canvas**: Only models whose `inputs` include `referenceVideos` (check `get_node_kind_details("llm")`) can watch connected video nodes directly. Never wire a `video` node into a text/image-only LLM.
- **Prompt compilation & high-volume rewrites**: Prefer fast `draft` or `standard` LLM tiers to minimize token credits per run, keeping meta-prompts strict so `outputText` stays pure.
- **Complex multi-shot narrative treatment / structured long scripts**: Use `standard` or `premium` reasoning tiers, then hand off structured outputs to 1-to-1 compiler LLMs.
- **Zero-credit alternative for deterministic text**: When prompts, scripts, or SRT captions are already known by you (the external agent), write them directly into `kind="text"` nodes (`0 credits`) instead of paying for a canvas `llm` node.

---

## State 5: Busy Queue, Content Review & Quota Recovery

1. **`status: "busy"` on a model entry**: Prefer a comparable non-busy model from `list_node_kinds`, or warn the user upfront about slower queueing and reduced batch counts.
2. **`discount` flags**: Check live `discount` and `credits_estimate` fields when optimizing cost across comparable models.
3. **`blocked_by_content_review` (Policy / Copyright rejection)**: Do NOT blindly re-run the same node and model — re-running rarely clears a policy filter. Inspect the prompt/reference for ambiguous triggers and **switch the node's `model` to an alternate model family** (guided by `best_for` / `avoid_when`) via `update_nodes`, then resume only from that node.
4. **`insufficient_credits` / `premium_membership_required`**: Stop immediately and point the user to FlowWall's top-up or subscription upgrade page. Never burn retries.
5. **`generation_concurrency_limit_reached` / `generation_rate_limited` / `generation_backlog_high`**: Respect `retry_after`, inspect returned `concurrency: {active, limit}`, and switch to single-batch `run_nodes(scope="selected")` rather than rapid sequential API spam.

---

## State 6: Final Clarity & Frame-Rate Delivery

Compare native generation vs post-enhancement before spending:

1. **Native 4K generation** (on models supporting `4K` natively): Pass `controls={"resolution": "4K", "detailxEnabled": "off"}` explicitly so built-in enhancement does not alter the pipeline unexpectedly. Best for clean flagship renders after draft approval.
2. **Built-in two-stage DetailX (`detailxEnabled="on"`)**: Inspect `resolution_options_by_control` in `get_node_kind_details("video", model)` when generating directly into enhanced 1K/2K/4K 48fps motion.
3. **Standalone `video_upscale` node (DetailX post-processing)**: Run ONLY on accepted/final clips (never on unreviewed drafts). Inspect live models via `get_node_kind_details("video_upscale")` and `get_recipe("video_upscale_delivery")`:
   - Choose the mobile-optimized fast/low-cost DetailX tier for clean 720P/1080P batches,
   - Choose the full-control Professional DetailX tier for 720P–4K skin/hair/lighting refinement,
   - Choose the Cinema DetailX tier (`>=1080P` input required) only for high-end 4K–12K depth-of-field preservation (and always `estimate_run_cost` first at higher resolutions),
   - Match target resolution to source quality (`<=480P` source -> target `1K`/1080P to avoid hallucinated artifacts; `>=720P` source -> `4K` when needed), keeping smooth `60fps` default unless cinematic `24fps`/`30fps` is requested,
   - Use plain `frame_interpolation` when spatial sharpness is already sufficient and only motion smoothness is needed.
