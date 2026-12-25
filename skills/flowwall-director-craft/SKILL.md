---
name: flowwall-director-craft
description: Direct AI video and image workflows on FlowWall MCP with master-level creative treatment, global style/subject visual anchors, reference-aware incremental prompting, and task-state model selection. Use when planning shots, choosing models, designing references, or writing prompts for FlowWall canvases or quick generations. Do NOT use for raw node layout/API wiring (pair with flowwall-canvas-architect), local media compression/upload (flowwall-asset-bridge), audio/voice boundary routing (flowwall-audio-voice-studio), finishing/export (flowwall-hybrid-finishing), or scaled multi-row batching (flowwall-batch-factory).
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp)
metadata:
  author: flowwallai
  version: "0.1.9"
---

# FlowWall Director Craft

Design FlowWall productions like a director building a visual pipeline, not a prompt gambler rolling single-shot dice.

## When to Use vs. When NOT to Use

- **Use this skill** whenever a creative request involves visual planning, shot breakdown, character/style consistency, multi-reference video/image generation, model selection across task states, or prompt engineering on FlowWall.
- **Do NOT use this skill alone** for:
  - Canvas wiring, `text`/`llm` architecture, and node placement -> hand off to `flowwall-canvas-architect`.
  - Uploading or pre-compressing local files -> hand off to `flowwall-asset-bridge`.
  - Selecting between `tts`, `music`, and `audio_generation` or cloning voices -> hand off to `flowwall-audio-voice-studio`.
  - Upscaling, code animation, timeline edits, or local/canvas assembly -> hand off to `flowwall-hybrid-finishing`.
  - Multi-SKU / CSV batch replication -> hand off to `flowwall-batch-factory`.

## Live Server Knowledge & Updates

1. Always query `list_node_kinds`, `get_node_kind_details`, `get_recipe`, `list_skills(category=..., query=...)` + `get_skill(...)`, and `estimate_run_cost` at runtime instead of relying on memory.
2. *(Local installs only)* If an MCP response announces a newer `recommended_skills_version` than `0.1.9`, finish your turn and ask before running `npx skills update` / `gh skill update` / `/plugin marketplace update flowwallai`.

---

## 1. Director's Treatment & Pacing

Before adding nodes, lock four creative decisions:

1. **3-Second Opening Hook**: Put the primary visual subject, the first meaningful motion or reveal, and the opening sound beat in the first 3 seconds. Avoid slow idle holds or explanatory title cards unless requested.
2. **Single-Action-Per-Shot Discipline**: Each generated video clip executes **one continuous action and camera move**. Never cram multi-scene plot jumps into a single short video prompt; split scenes into separate shot nodes and vary shot scale cleanly (`Wide` -> `Medium` -> `Close-Up` -> `Insert`).
3. **Three-Layer Separation**: Decide what belongs in each layer before writing a single prompt:
   - **Picture layer**: Generated shots, animated stills, user footage, or full-frame programmatic motion graphics.
   - **Sound layer**: Voiceover/dialogue, original score/BGM, and spot SFX kept cleanly separated for mixing.
   - **Text & Graphics layer**: Exact typography, titles, captions, UI mockups, logos, and lower thirds belong in `subtitle`, `svg_animation`, or post overlays — never ask video diffusion models to hallucinate dense legible text unless specifically integrated into a physical scene prop.
4. **Reserved Negative Space**: When a shot will carry titles, product callouts, or subtitles later, compose the shot with clean visual breathing room (plain wall, sky, soft-focus background) in the storyboard prompt so post layers remain legible.

---

## 2. Global Visual Anchor Architecture

In a visual workflow canvas, consistency comes from **graph topology**, not repeating adjectives across twenty prompts.

1. **Build Project-Level Anchors Upstream**:
   - **Style Anchor (`image` or `asset_url` node)**: Defines palette, lighting mood, rendering medium, texture, and lens language. **Invariant**: Once visual style is locked, wire the Style Anchor into *every* downstream character sheet, scene sheet, and storyboard image node so the entire project shares one visual universe.
   - **Subject / Product Anchors (`image`, `asset_url`, or `avatar` via `list_subjects`)**: Lock character face/outfit or product geometry/labels once.
   - **Scene / Environment Anchors**: Establish recurring locations before generating individual shots.
2. **Generate Storyboard Frames Before Expensive Video**: When shots require complex multi-subject staging or precise camera framing, compose a storyboard still first using the Style + Subject + Scene anchors, inspect it, and only then animate it.
3. **Choose the Right Video Reference Mode** (always verify exact handles via `get_node_kind_details("video", <model>)`):
   - **Multi-reference models (`seedanceReferenceMode="references"` or equivalent)**: Default to all-purpose `references` mode for new shots where subjects, props, or composition references collaborate freely.
   - **First/Last-Frame-First models (`kling_4_5_preview`) & strict endpoint shots (`frames` mode: `startFrame` / `endFrame`)**:
     - `kling_4_5_preview` (3–45s native audio, 480P 14-day draft -> 1080P final or DetailX 1K/2K) exposes ONLY `startFrame` / `endFrame` / `prompt` (no omni/video/audio `references` port; `endFrame` requires `startFrame`). Load `ref:first-last-frame-storyboard-images` to derive a matched `endFrame` from an approved `startFrame` (never generate two independent images), then follow `ref:kling45-first-last-frame-studio` for transition choreography, boundary-frame relay extensions, and draft-to-final approval.
     - Use `frames` mode (`startFrame` / `endFrame`) on multi-mode models when: (1) exact opening pose/framing (`startFrame`) or exact ending state (`endFrame`) is mandatory, (2) continuing seamlessly from the final frame of a prior shot, or (3) generating a seamless loop by wiring the **same image** into both `startFrame` and `endFrame` (check `get_recipe("seamless_loop_video")`).
   - Never force a pure appearance reference image into `startFrame` to accommodate a frames-only model — route multi-asset or video-editing shots to a model that supports `references` / `videoEdit` instead.

---

## 3. Reference-Aware Incremental Prompting

When upstream images, frames, or reference videos are wired into a node, they already supply visual appearance. Repeating what the image already shows bloats tokens and fights the reference weights.

- **Bind Every Reference Explicitly by `@name`**: Check `prompt_bindings` from `get_canvas`/`inspect_nodes` (or `nodes[].name` from `add_nodes`) and assign each `@name`'s role in 2–5 words (e.g., `@style-anchor` for visual style, `@hero` for character); follow `@name` naming hygiene in `flowwall-canvas-architect`.
- **Describe Only Delta, Motion, Camera & Audio**:
  - **Do write**: Subject movement trajectory, expression shift, interaction with props, camera move (dolly in, gentle orbit, handheld push), lighting transition, and ambient sound/dialogue cue.
  - **Do NOT write**: Re-inventories of hair color, facial features, dress seams, or room wallpaper already visible in `@hero` or `@scene`, unless you are intentionally changing one specific detail.
- **Zero Workflow Scaffolding Inside Node Prompts**: Never put `"Create a video of..."`, `"Shot 1:"`, `"Video prompt:"`, `"16:9, 1080p, 6s"`, Markdown headings, or JSON inside a generation node's `prompt`. Technical parameters belong in `controls`; editorial notes belong in your chat reply.
- **Language Matching**: Write the prompt in the same language the user requested for the creative piece unless a loaded `system:*` model skill explicitly prescribes otherwise.

---

## 4. Task-State Model Routing & Live Verification Workflow

Do not treat model selection as one-size-fits-all. Pick models by **current task state** using the live catalog:

1. Call `list_node_kinds()` (check `tier`, `best_for`, `avoid_when`, `status`, `discount`, and `free_trials` / `membership_notice`).
2. Load [references/model-routing-by-stage.md](references/model-routing-by-stage.md) (MCP: `get_skill("mcp:flowwall-director-craft/model-routing-by-stage")`) to match the current task state.
3. Inspect exact ports and parameter constraints with `get_node_kind_details(kind, model)`.
4. Load the model's current prompt rules via `get_skill("system:...")` before finalizing any non-trivial prompt.
5. For complex multi-shot or video jobs, verify costs via `estimate_run_cost` before execution and validate visual output on a single pilot unit before scaling up.

## 5. Proactive Craft, Script & Storyboard Skill Lookup

Do NOT write scripts, storyboards, video breakdowns, character sheets, or specialized genre briefs from scratch when a dedicated FlowWall craft exists on the server. Before drafting, load the matching `system:*` / `ref:*` / `pack:*` skill(s) via `get_skill` (or discover more with `list_skills(category=..., query=...)` using English or Chinese keywords):

| Creator Scenario | Proactive Server Skill Lookup (`get_skill` / `list_skills`) |
| :--- | :--- |
| **Scripts & Storyboards** (drama script, N-grid storyboard, matched start/end keyframe pairs, shot units, shot upgrade, camera language) | `ref:short-drama-series-bible`, `ref:n-grid-storyboard-from-script`, `ref:first-last-frame-storyboard-images` (start/end keyframe image pair derivation & 3x3 camera control sheets), `ref:script-to-video-units`, `ref:shot-language-upgrader`, `ref:camera-language-designer`, `system:StoryboardScriptSpec` (script/storyboard draft -> Seedance prompt), `pack:short-drama-story-and-shot-library` |
| **Reference-Video Breakdown & Viral Remake** | `system:VideoShotBreakdown`, `ref:viral-video-replicator`, `ref:video-deconstruction-report` |
| **Character / Scene / Style Anchors** | `ref:character-reference-sheet`, `ref:character-scene-master-sheet`, `ref:script-visual-asset-groups`, `ref:film-shot-style-cards`, `pack:visual-style-library` |
| **Video Prompting, Action & Acting** | `system:Seedance25PromptOptimization`, `system:MiniMaxH3PromptOptimization`, `system:Kling40PromptOptimization` (general Kling 4.5/4.0), `ref:kling45-first-last-frame-studio` (Kling 4.5 first/last-frame choreography, 480P->1080P draft-to-final & boundary-frame relay), `system:Kling45ActionTensionOptimization` + `ref:kling45-action-tension` + `pack:kling45-action-tension-playbooks` (Kling 4.5 high-tension action/fight/chase/impact/ink transitions), `system:Wan30HappyWanPromptOptimization`, `ref:video-prompt-writer`, `ref:fight-scene-choreography`, `ref:micro-expression-performance`, `pack:multi-shot-rhythm-and-wording` |
| **Ads / TVC / Product & App Launch** | `list_skills(category="ads")` (e.g. `ref:product-brief-promo-video`, `ref:minimalist-product-ad`, `ref:software-product-promo-film`, `ref:typography-product-tvc`) |
| **Short Drama / Animation / UGC / Explainer / MV / Motion** | `list_skills(category="drama")` / `"animation"` / `"ugc"` / `"explainer"` / `"mv"` / `"motion"` |
| **Images, E-Commerce, Posters, Anime & Wallpaper** | `list_skills(category="image")` + anti-clutter & cross-medium art direction (`ref:multi-style-art-direction`, `pack:contemporary-visual-style-matrix`, `ref:image-prompt-doctor`, `ref:cover-designer`) + matching model spec (`system:GPTImagePromptOptimization`, `system:NanoBananaPromptOptimization`, `system:MiniMaxH3ImagePromptOptimization`, `system:WallpaperImageGen`, `system:WallpaperMotionGeneration`) |

### Adapting In-Site `ref:*` Sensory Tool Mentions for External MCP / CLI

Server-hosted `ref:*` crafts were authored for both FlowWall's in-site Flow Agent and external MCP/CLI agents. When a `ref:*` document references an in-site sensory helper not exposed on MCP, apply the direct MCP / local equivalent instead of calling an unregistered tool name:

- `watch_video` / `look_at` → Inspect returned media URLs in your multimodal host, sample frames with local `ffmpeg`, or wire `referenceVideos` / `referenceImages` into a video-capable canvas `llm` node and read `read_node_output`.
- `measure_media` / `listen` → Run local `ffprobe` / host audio inspection (duration, loudness, speech timing, beats) or inspect via a multimodal canvas `llm` node.
- `grab_frame` / `split_by_cuts` → Extract exact boundary frames or cut clips locally via `ffmpeg` and upload via `flowwall-asset-bridge`, or trim directly in `composition` (`apply_video_edit`).
- `check_production` / `check_clear_area` → Verify wiring, handles, text-safe areas, and overlays using `get_canvas(detail="full")`, `inspect_nodes`, and `preview_video_edit`.
- `build_cut_subtitles` → Build aligned SRT text from measured clip timing into a `kind="text"` node connected to a `subtitle` node (or burn locally in Track A FFmpeg).

## References

- Read [references/model-routing-by-stage.md](references/model-routing-by-stage.md) (MCP: `get_skill("mcp:flowwall-director-craft/model-routing-by-stage")`) when routing across draft/production tiers, special image formats, video modes, canvas LLMs, error recovery, or DetailX vs. native 4K delivery.
