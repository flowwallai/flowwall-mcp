---
name: flowwall-director-craft
description: Direct AI video and image workflows on FlowWall MCP with master-level creative treatment, global style/subject visual anchors, reference-aware incremental prompting, and task-state model selection. Use when planning shots, choosing models, designing references, or writing prompts for FlowWall canvases or quick generations. Do NOT use for raw node layout/API wiring (pair with flowwall-canvas-architect), local media compression/upload (flowwall-asset-bridge), audio/voice boundary routing (flowwall-audio-voice-studio), finishing/export (flowwall-hybrid-finishing), or scaled multi-row batching (flowwall-batch-factory).
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp)
metadata:
  author: flowwallai
  version: "0.1.0"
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

## Live Server Knowledge & Update Discipline

1. **Always query live platform truth**: Never guess active models, control options, reference limits, or credit costs from memory. Query `list_node_kinds`, `get_node_kind_details`, `get_recipe`, `list_skills`, `get_skill`, and `estimate_run_cost` at runtime.
2. **Pull model-specific prompt skills dynamically**: Before writing final generation prompts for a target model family, call `list_skills(category="model")` and `get_skill` for the matching `system:*` prompt specification, and call `get_recipe` for non-trivial graph topologies (loops, multi-shot films, draft-to-final, overlays).
3. **Update notice check**: If any FlowWall MCP response reports a `recommended_skills_version` or `latest_skills_version` higher than this skill's `metadata.version` (`0.1.0`), finish your current response cleanly and tell the user an official skill update is available, asking before running `npx skills update`, `gh skill update`, or `/plugin marketplace update flowwallai`.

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
   - **Default to all-purpose `references` mode** (`seedanceReferenceMode="references"` or equivalent) for new shots where subjects, props, or composition references collaborate freely.
   - **Use `frames` mode (`startFrame` / `endFrame`) ONLY when**:
     1. Exact opening pose/framing (`startFrame`) or exact ending state (`endFrame`) is mandatory,
     2. Continuing seamlessly from the final frame of a prior shot, or
     3. Generating a seamless loop by wiring the **same image** into both `startFrame` and `endFrame` (check `get_recipe("seamless_loop_video")`).
   - Never assume an image should automatically go to `startFrame`; verify the model's `feature_modes` first.

---

## 3. Reference-Aware Incremental Prompting

When upstream images, frames, or reference videos are wired into a node, they already supply visual appearance. Repeating what the image already shows bloats tokens and fights the reference weights.

- **Bind Every Reference Explicitly by `@name`**: Check `prompt_bindings` from `get_canvas` or `inspect_nodes` (or read back final `nodes[].name` from `add_nodes`). Assign each `@name` its role in 2–5 words (for example: `@style-anchor` for visual style, `@hero` for the character, `@hero-jacket` for wardrobe).
- **Never Use Positional References**: Ban `"reference image 1"`, `"the first image"`, `"参考图1"`. Positional text breaks silently whenever edges change.
- **Describe Only Delta, Motion, Camera & Audio**:
  - **Do write**: Subject movement trajectory, expression shift, interaction with props, camera move (dolly in, gentle orbit, handheld push), lighting transition, and ambient sound/dialogue cue.
  - **Do NOT write**: Re-inventories of hair color, facial features, dress seams, or room wallpaper already visible in `@hero` or `@scene`, unless you are intentionally changing one specific detail.
- **Zero Workflow Scaffolding Inside Node Prompts**: Never put `"Create a video of..."`, `"Shot 1:"`, `"Video prompt:"`, `"16:9, 1080p, 6s"`, Markdown headings, or JSON inside a generation node's `prompt`. Technical parameters belong in `controls`; editorial notes belong in your chat reply.
- **Language Matching**: Write the prompt in the same language the user requested for the creative piece unless a loaded `system:*` model skill explicitly prescribes otherwise.

---

## 4. Task-State Model Routing & Live Verification Workflow

Do not treat model selection as one-size-fits-all. Pick models by **current task state** using the live catalog:

1. Call `list_node_kinds()` (check `tier`, `best_for`, `avoid_when`, `status`, `discount`, and `free_trials` / `membership_notice`).
2. Consult `references/model-routing-by-stage.md` to match the user's current state (Exploration/Draft -> Fine Control -> Video Mode Matrix -> Canvas Multimodal LLM -> Constrained/Recovery -> Final Delivery).
3. Inspect exact ports and parameter constraints with `get_node_kind_details(kind, model)`.
4. Load the model's current prompt rules via `get_skill("system:...")` before finalizing any non-trivial prompt.
5. For complex multi-shot or video jobs, verify costs via `estimate_run_cost` before execution and validate visual output on a single pilot unit before scaling up.

## References

- Read [references/model-routing-by-stage.md](references/model-routing-by-stage.md) whenever choosing between models across draft/production tiers, special image formats (transparent PNG / native GIF), video edit/extend/long modes, canvas multimodal LLMs, error recovery, or DetailX vs native 4K delivery.
