# Task-State Model Routing Guide

Always treat `list_node_kinds` and `get_node_kind_details` as the single live source of truth for currently enabled model IDs, tiers, reference limits, credit estimates (`credits_estimate`), and real-time filtered **`routing_recommendations`** (`list_node_kinds().routing_recommendations`).

- **Live availability gate**: FlowWall enables and retires models dynamically without restart. **NEVER pick or recommend any model absent from live `list_node_kinds()`** — if a model is closed or unavailable for the current account, `routing_recommendations` automatically omits it and promotes the next enabled candidate.
- **True cost benchmark (720P/768P + DetailX)**: NEVER judge video cost by 480P draft prices alone. For cost-sensitive HD delivery (ads, ecommerce, batch pipelines), proactively recommend **DetailX mode** (`detailxEnabled="on"`, `detailxQuality="standard"`, `1K`/`2K`) — it routinely costs substantially less than native 720P/1080P while delivering enhanced HD/2K 48fps output. When comparing native outputs, benchmark at **standard 720P/768P** and always verify live pricing via `credits_estimate` / `estimate_run_cost`.

---

## State 1: Exploration & Cost-Controlled Prototyping (`draft`)

- **Goal**: Validate visual direction, composition, or motion rhythm before committing full production credits.
- **Image exploration**: Filter `list_node_kinds` image models with `tier="draft"` or fast creative defaults at base resolution and `count="1"`. Do NOT prototype prompts on `premium` models.
- **Video exploration**:
  - For models supporting low-cost draft-to-final previews (check `get_node_kind_details` and `get_recipe("seedance_draft_to_final")` — e.g. `seedanceDraft="on"` 7-day drafts or native `480P` 14-day drafts on supported long-form models), run a draft preview first (`detailxEnabled="off"`), review motion with the user, and finalize only approved takes to `1080P` or native `4K` via `seedance_draft_source_result_id`.
  - For budget-sensitive direct HD tests, prefer `tier="draft"`/`standard` value video models with `detailxEnabled="on"` and `detailxQuality="standard"` (`1K`) and run **1 clip** before scaling a full storyboard.
- **New-account OAuth free trials**: When `explore_flowwall` or `list_node_kinds` returns `free_trials.eligible == true`, configure trial nodes within the exact rules returned in `free_trials.buckets` (so testing costs `0 credits`). If authenticated via API key (`api_key_auth_excluded`) or encountering `premium_membership_required`, inform the user directly without inventing workarounds.

---

## State 2: Scenario-Matched Image Generation & Editing

Read `list_node_kinds().routing_recommendations.scenarios` (domain=`image`) and live `best_for` / `avoid_when` metadata before selecting:

| Task Need | Selection Rule (Verify Live via `list_node_kinds` & `get_node_kind_details("image", model)`) | Key Controls & Pitfalls |
| :--- | :--- | :--- |
| **From-scratch creative ideation & posters** | Creative default workhorse (`image_creative_ideation` primary; step up to next-gen high-complexity variants for intricate layouts) | Strong balance of prompt fidelity, typography, and low cost per take. Load `system:GPTImagePromptOptimization` + `ref:multi-style-art-direction` (`pack:contemporary-visual-style-matrix`) to prevent visual clutter and generic AI aesthetics across full-frame anime, environmental portraits, and minimalist design; tune `complexity` on supported models (`low` for minimal/negative-space, `medium` for anime/portraits, `high` for dense layouts). If a user questions image quality/sharpness, note that MCP returns preview renditions (full-resolution originals are on the website) and suggest stepping up the model's `quality` tier only when needed. |
| **Precision image edits & local modifications** | Editing-first multi-reference model family (`image_precision_edit` primary, supporting up to 14 references & high consistency) | Wire source image(s) into `referenceImages`; switch to high-quality precision-text fallback when preserving tiny logos/text. |
| **Transparent cutouts / stickers / alpha overlays / layer split** | Models whose `controls` include `transparentBackground` or `layer_split` eligibility | Set `transparentBackground="on"` AND `outputFormat="png"` (or `webp` where supported). |
| **Native 9-frame animated GIFs** (stickers, badges, short loops) | Check `controls.outputFormat` options for `"gif"` | Set `outputFormat="gif"`; keep `transparentBackground="off"` and single image count; follow `get_recipe("gif_animation")`. |
| **Relaxed-moderation creative & content-review fallback / dense small text** | Follow `image_moderation_lenient_18plus` priority order from live `routing_recommendations` | When `blocked_by_content_review` occurs, switch directly to the next enabled model in the fallback chain instead of blind retries. |
| **Stylized illustration / anime artistic direction** | Artistic/stylized models where `prompt_style` notes tag/phrase syntax | Read `prompt_style` carefully — phrase-based models reject conversational prose instructions. |

---

## State 3: Scenario × Cost × Moderation Video Routing

Read `list_node_kinds().routing_recommendations.scenarios` (domain=`video`), `feature_modes`, `duration_seconds`, and `reference_limits` in `get_node_kind_details("video", model)` before wiring:

- **Animation & extended native-audio narratives (up to 45s)**: Prefer the top enabled model in `video_animation_narrative` (pairs well with DetailX `1K`/`2K` cost savings or 480P draft -> 1080P finalization). Check `feature_modes` / `reference_limits` carefully: when the model only supports text-to-video + first/last frames (`startFrame` + optional `endFrame`), load `ref:first-last-frame-storyboard-images` to derive a matched end frame from an approved start frame and `ref:kling45-first-last-frame-studio` for transition choreography & draft-to-final review; if your shot requires multi-character omni references or video editing, never force an appearance image into `startFrame` — step to the next enabled multi-reference candidate in `recommended_models`.
- **Cost-sensitive ads, ecommerce & batch pipelines**: Follow `video_cost_sensitive_ads` and proactively offer **DetailX mode** (`detailxEnabled="on"`, `detailxQuality="standard"`, `1K`/`2K`) rather than paying full native 720P/1080P rates; when comparing native tiers, benchmark at standard 720P/768P.
- **Relaxed video moderation / review fallback**: Follow `video_moderation_lenient` from live `routing_recommendations` (prioritizing the platform's most lenient enabled video model) when prompts involve edgy fashion/action or trigger upstream safety/copyright filters on stricter families.
- **Multi-character serialized drama, `videoEdit`, `videoExtend` & `longVideo`**: Follow `video_drama_multiref` — pick models whose native `duration_seconds`, `feature_modes`, and `reference_limits` fit the shot without unnecessary cuts. For `videoEdit`, aspect ratio and duration lock to the source clip; describe ONLY requested changes using `@source`.
- **Ultra-short hooks (1–3s)** & **Action / Native 4K HDR cinema**: Match `video_ultra_short_hook` and `video_action_cinema_hdr` from live `routing_recommendations`.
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
3. **`blocked_by_content_review` (Policy / Copyright rejection)**: Do NOT blindly re-run the same node and model — re-running rarely clears a policy filter. Inspect the prompt/reference for ambiguous triggers and **switch the node's `model` to the next live candidate in `routing_recommendations` (`image_moderation_lenient_18plus` or `video_moderation_lenient`)** via `update_nodes`, then resume only from that node.
4. **`insufficient_credits` / `premium_membership_required`**: Stop immediately and point the user to FlowWall's top-up or subscription upgrade page. Never burn retries.
5. **`generation_concurrency_limit_reached` / `generation_rate_limited` / `generation_backlog_high`**: Respect `retry_after`, inspect returned `concurrency: {active, limit}`, and switch to single-batch `run_nodes(scope="selected")` rather than rapid sequential API spam.

---

## State 6: Final Clarity & Frame-Rate Delivery

Compare native generation vs post-enhancement before spending:

1. **Native 4K generation** (on models supporting `4K` natively): Pass `controls={"resolution": "4K", "detailxEnabled": "off"}` explicitly so built-in enhancement does not alter the pipeline unexpectedly. Best for clean flagship renders after draft approval.
2. **Built-in two-stage DetailX (`detailxEnabled="on"`) — primary cost-saving HD route**: Inspect `resolution_options_by_control` in `get_node_kind_details("video", model)`. Pairing `detailxEnabled="on"` with `detailxQuality="standard"` (`1K`/`2K`) routinely delivers sharp 48fps output at a fraction of native 720P/1080P cost; switch to `detailxQuality="high"` when prioritizing higher spatial texture fidelity.
3. **Standalone `video_upscale` node (DetailX post-processing)**: Run ONLY on accepted/final clips (never on unreviewed drafts). Inspect live models via `get_node_kind_details("video_upscale")` and `get_recipe("video_upscale_delivery")`:
   - Choose the mobile-optimized fast/low-cost DetailX tier for clean 720P/1080P batches,
   - Choose the full-control Professional DetailX tier for 720P–4K skin/hair/lighting refinement,
   - Choose the Cinema DetailX tier (`>=1080P` input required) only for high-end 4K–12K depth-of-field preservation (and always `estimate_run_cost` first at higher resolutions),
   - Match target resolution to source quality (`<=480P` source -> target `1K`/1080P to avoid hallucinated artifacts; `>=720P` source -> `4K` when needed), keeping smooth `60fps` default unless cinematic `24fps`/`30fps` is requested,
   - Use plain `frame_interpolation` when spatial sharpness is already sufficient and only motion smoothness is needed.
