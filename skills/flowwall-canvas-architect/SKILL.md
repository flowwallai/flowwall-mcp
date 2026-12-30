---
name: flowwall-canvas-architect
description: Architect readable, reusable visual Flow canvases on FlowWall MCP with clean column zoning, externalized text prompt nodes, strict @name handles, and living LLM workflows (multi-slot derived text outputs via export or 1-to-1 prompt compilers). Use when creating, structuring, inspecting, editing, or troubleshooting Flow canvases. Do NOT use for quick throwaway one-shot image/video calls without canvas persistence, direct multi-SKU CSV batch orchestration (pair with flowwall-batch-factory), local file upload/compression (flowwall-asset-bridge), or final video/FFmpeg finishing (flowwall-hybrid-finishing).
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp)
metadata:
  author: flowwallai
  version: "0.2.4"
---

# FlowWall Canvas Architect

Build FlowWall graphs that human creators can immediately read, edit in the browser, and reuse by swapping upstream inputs.

## When to Use vs. When NOT to Use

- **Use this skill** whenever creating a Flow canvas, designing node topology, connecting `text` or `llm` nodes, organizing visual groups, updating/rewiring nodes, or inspecting canvas state.
- **Do NOT use this skill** for:
  - Collaborative (shared) canvas writes — MCP writes/runs/template-publishes are forbidden on collaborative flows (`409 collaborative_flow_rest_write_forbidden` / `422 collaborative_flow_run_document_required`). Inspect read-only via `get_canvas` / `inspect_nodes` and ask the user to duplicate into a private canvas first.
  - Pure one-shot throwaway requests where the user explicitly asks not to build a workflow.
  - High-volume batch runs (use `flowwall-batch-factory` on top of this canvas architecture).

## Live Server Knowledge & Updates

1. Discover live node types, controls (`list_node_kinds`, `get_node_kind_details`), and non-trivial wiring patterns (`get_recipe`) before calling `add_nodes`.
2. *(Local installs only)* If an MCP response announces a newer `recommended_skills_version` than `0.2.4`, finish your turn and ask before updating local skills.

---

## 1. Visual Readability & Canvas Hygiene Rules

### Rule A — Externalize Long Prompts & Editable Briefs into `text` Nodes
- **Hard Server Gate**: Non-`text` / non-`llm` generation nodes (`image`, `video`, `tts`, `music`, `audio_generation`, `svg_animation`) **reject** inline `prompt` strings longer than **300 characters OR 3 non-empty lines** (`prompt_text_node_required`).
- **Best Practice**: Put any multi-sentence prompt AND all user-editable upstream creative inputs (product selling points, story synopsis, voiceover script, lyrics, SRT captions) inside dedicated `kind="text"` nodes wired to `target_handle="prompt"` (or `lyrics` / `text`) in the **same `add_nodes` call** so auto-layout places them cleanly in the preceding column.
- **Readable Text Box Sizing**: The server automatically sizes newly created or lengthened `text` nodes to fit their content comfortably (up to `960x960`, keeping long prompts within 1–2 pages) and spaces connected/neighboring nodes cleanly. To resize existing cramped `text` cards on a canvas in one call, pass `auto_size=True` (or explicit `width`/`height` for `text` `220..960 x 150..960` and `llm` `320..960 x 256..1040`) to `update_nodes` — connected nodes and group frames automatically adjust to prevent overlap.
- Editing or creating `text` nodes costs `0 credits`.

### Rule B — Modular Left-to-Right Zoning & Grouping
Always omit `x`/`y` on `add_nodes` and pass `edges` in the same call so the server auto-layout arranges upstream-left to downstream-right cleanly without overlap:

```text
[Col 1: Inputs & Global Anchors] -> [Col 2: Living LLM Brains / Text Prompts] -> [Col 3: Image & Storyboard Stills] -> [Col 4: Video & DetailX Upscale] -> [Col 5: Audio / Overlay Assets] -> [Col 6: Composition (attached after assets verify)]
```

- **Group by logical stage**: Use `group_nodes` to wrap related zones (for example `"01 Global Anchors"`, `"02 Prompt Brains"`, `"03 Keyframes"`, `"04 Video Shots"`).
- **Move groups, not individual members**: To reposition grouped nodes on the canvas, pass the **group node ID** directly to `move_nodes` (or `update_nodes` with `x`/`y`) — all member nodes inside that group automatically translate together by the same offset. Do NOT reposition grouped member nodes one by one.
- **Automatic sibling grids**: Name parallel sibling nodes with a shared prefix and numeric index (`shot-1`, `shot-2`, `shot-3`, `shot-4`...) so 4+ siblings auto-pack into tidy grids.
- **Defer `composition` attachment**: Build, inspect, and accept upstream visual/audio assets before attaching `composition` at the right edge when canvas-level timeline assembly is desired.
- **Widget Card Hygiene**: Call `get_canvas_preview(flow_id)` **at most ONCE** after laying out or materially restructuring a canvas (every call renders a new chat card), and always share the clickable `canvas_url` with the user. Use `get_canvas` (`detail="compact"` default) and `inspect_nodes` for silent internal reads.

### Rule C — Clean `@name` Handles
- A downstream prompt matches `@name` **literally and completely**.
- Pass short, concrete, single-token `title` strings named after what the node *holds* (`style-anchor`, `hero-cat`, `shot-1`, `product-bottle`), never after its node type (`Image`, `Video`, `Image 3`) and without spaces or `|`.
- **Mandatory read-back**: The server normalizes spaces/separators to hyphens and guarantees uniqueness. ALWAYS read `nodes[].name` from the `add_nodes` response (or `prompt_bindings` from `get_canvas`) before writing `@name` inside downstream prompts.
- **No dangling references**: `reference_image_urls` attached directly inside a generator cannot be `@`-referenced or shared downstream. For reusable assets, create a source node via `add_nodes(kind=..., asset_url=...)` and wire it in.

### Rule D — Live Browser Choreography, Build Order & Session Etiquette
When the user has the private canvas open in their browser, FlowWall renders a live simulated Agent cursor, step-by-step node/wire animations, smart camera follow, and an active MCP control capsule at the bottom of the screen (temporarily locking out the webpage's built-in FlowAgent to prevent concurrent edits):
- **Proactive one-line canvas shortcut link**: Every canvas read/write/run tool returns `canvas_url`. Whenever you create a new canvas or begin modifying/running an existing canvas, immediately give the user a concise one-line clickable link (for example, `👉 打开画布实时查看：<canvas_url>`) in your reply — do NOT wait until all multi-step work is already finished to share the link.
- **Order `nodes` & `edges` upstream-to-downstream**: List `nodes` in `add_nodes` from left-column inputs/prompts to right-column generators, and include their `edges` in the same call. For large multi-stage workflows, build stage by stage (`anchors & prompts` -> `keyframes` -> `videos & audio` -> `composition`) so the user watches a clear, cinematic construction sequence rather than chaotic jumps.
- **Never hand-guess multi-node coordinates**: Omit `x` and `y` on `add_nodes` (multi-node or wired batches always use server topological & viewport-aware auto-layout; use `move_nodes` only for deliberate post-build repositioning).
- **Clean session handoff**: Keep the live MCP session active across the whole turn (including reads, planning, auxiliary tool lookups, and `get_canvas_preview`). Once **all** canvas work for the current user turn is finished and right before sending your final reply, call `finish_canvas_session(flow_id)` **once** (0 credits, no chat card) so the webpage cleanly exits live MCP control mode and restores built-in FlowAgent immediately. Do not call it between intermediate steps.
- **Honor user Stop & mutual exclusion immediately**:
  - If any tool returns `code: "user_stopped_mcp_session"`, the user clicked **Stop** on the canvas UI. Immediately halt all further canvas mutations and runs in this turn, and ask the user what they would like to adjust.
  - If any tool returns `code: "builtin_agent_busy"`, the webpage's built-in FlowAgent is currently executing on that canvas. Do not retry in a loop; tell the user and wait until the built-in task finishes or is stopped.

---

## 2. Living Workflows with Canvas `llm` Nodes (Stage-Decomposed)

A static canvas (`text` -> `video`) only renders one hardcoded prompt. A **living workflow** decomposes creative production into **stage-focused canvas `llm` nodes** — each assigned ONE stage skill via `controls.llmSkill` (check `get_node_kind_details("llm")` for the live 5-stage catalog) — so swapping an upstream brief, product photo, or downstream generator model cleanly reruns only the affected stage:

1. **Assign ONE Stage Skill per `llm` Node (5 Creative Stages)**:
   - **Stage 1 — Story & Script (`story_script`)**: `DramaScriptPlanner`, `NarrativeCopyScript`, `ScriptHumanizer`, `VisualArtDirection`
   - **Stage 2 — Genre Storyboard (`storyboard`, all enforce 0.1s dynamic pacing)**: `DramaStoryboard`, `CommercialAdStoryboard`, `AnimeMvStoryboard`, `ExplainerUgcStoryboard`, `GridKeyframeStoryboard`
   - **Stage 3 — Directing & Performance (`directing`)**: `ShotLanguageUpgrade`, `ActionChoreography`, `MicroExpressionDirection`
   - **Stage 4 — Breakdown & Assets (`analysis`)**: `VideoShotBreakdown`, `VideoDeconstructionReport`, `VideoAnalysis`, `ScriptAssetExtraction`
   - **Stage 5 — Prompt Conversion (`prompt_compile`, auto-adapts to wired downstream models)**: `VideoPromptCompile`, `ImagePromptCompile`, `AudioPromptCompile` — automatically traces wired downstream generators (1–2 hops) and injects the exact target model/mode syntax rules at runtime, stripping human storyboard commentary and binding `@names`.
   - Keep each `llm` node's `prompt` concise (task goal, duration/aspect constraints, what to preserve) — let `controls.llmSkill` carry the craft rules instead of duplicating long meta-prompts. Skip intermediate script/storyboard stages for simple single-shot requests.

### Two Output Ports on Canvas `llm` Nodes
1. **Multi-Slot Derived Text Outputs (`export` port + `controls.llmAutoTextNodes="on"`, up to 10 slots)**:
   - One `llm` node can output **1–10 independent derived `text` nodes** on the right, keeping commentary/explanations in `llm.outputText` while each clean deliverable (script, per-shot prompt, voiceover copy) lands in its own editable `text` node wired to its own downstream generator.
   - **Pre-wired fixed slots (best for reusable workflows, templates, and dense multi-row canvases)**: Create named `kind="text"` nodes and wire `{source: "#llm", source_handle: "export", target: "#text"}` (then `#text -> generator.prompt`) — OR wire `{source: "#llm", source_handle: "export", target: "#generator", target_handle: "prompt"}` to let the server auto-insert a derived `text` node in between (both automatically enable `llmAutoTextNodes="on"` and return `inserted_nodes`). Re-running updates those fixed slots in place while preserving custom titles, parent group membership, and downstream wiring.
   - **0-slot auto-creation**: Run an `llm` node with `llmAutoTextNodes="on"` and 0 connected export slots to let the model decide how many text nodes (0–10) to create on the first run; once created, those canvas nodes become fixed slots for subsequent reruns. On multi-row or dense canvases, call `arrange_canvas` (and `group_nodes` if needed) right after 0-slot auto-creation completes so newly inserted cards stay neatly grouped next to their source `llm` instead of drifting below unrelated workflow rows.
   - **Stage-first slot sizing & wave pacing**: For dense multi-shot stories (e.g. a 30s 14–18 shot drama), run the storyboard `llm` first, read its natural scene/generation groups via `read_node_output`, and wire `VideoPromptCompile` slots + downstream video units aligned to those real scene boundaries (typically **3–6 cuts / 5–12s per unit**, <= 8 cuts per 15s clip) rather than blindly slicing mid-shot at 15.0s. Prefer fast, reliable high-instruction LLM tiers from `get_node_kind_details("llm")` over slow deep-reasoning tiers in parallel multi-stage pipelines, and pace concurrent LLM runs in tidy waves (<= 3–4 LLM nodes per wave).
   - **Chat-mode editing (`llmChat="on"`)**: Full content of all derived text nodes stays in conversation context, manual user edits on derived text nodes sync into the next turn, and partial slot updates or adding new slots (up to 10) are supported.
2. **Direct 1-to-1 Pure Prompt Compiler (`output` port + `controls.llmAutoTextNodes="off"`)**:
   - Feeds `llm.outputText` verbatim into ONE connected generator's `prompt` handle with zero extra text boxes.
   - Never wire `llm.output` with a multi-shot breakdown directly into multiple `video` `prompt` handles — use the `export` multi-slot pattern above for 2–10 deliverables (or a Hierarchical Brain Topology when exceeding 10 slots).
   - Every direct 1-to-1 prompt-compiler `llm` MUST explicitly instruct: *"Output ONLY the final generation prompt text. No greetings, no Markdown headings, no bullet labels, no commentary. Bind wired inputs using these exact tokens: @hero, @style."*
3. **Multimodal Source Recognition**: Wire user product photos (`referenceImages`) or reference videos (`referenceVideos` — verify video support on the chosen `llm` via `get_node_kind_details("llm", model)` first) alongside a short brief `text` node into the `llm` node to extract visual attributes, pacing, or shot breakdowns.
4. **Read Before Spending Downstream**: After running `llm` nodes (`run_nodes`), inspect `derived_text_nodes` in `get_run_status` / `get_canvas` / `read_node_output(flow_id, llm_node_id)`, and read the full un-truncated text of the `llm` and each derived `text` node via `read_node_output` until `complete == true` before triggering downstream `image`/`video` runs.

---

## 3. Execution & Safe Mutation Loop

1. Inspect state: `list_flows` -> `get_canvas(flow_id, detail="compact")` (use `inspect_nodes` for full prompts, timelines, or version histories).
2. Build/edit safely: `add_nodes` (use `client_ref` for replayable creation) / `update_nodes` (pass `expected_revision` after reads so concurrent browser edits are never clobbered).
3. Preview & Quote: `get_canvas_preview(flow_id)` once -> `estimate_run_cost(flow_id, node_id, scope)` -> tell the user the credit estimate and balance.
4. Execute & Poll Quietly: `run_nodes(...)` -> poll `get_run_status(flow_id, run_id)` calmly (~5–30s depending on media type; remember `get_run_status` advances server-side pipeline steps and emits no chat card). Report actual `credits.spent`, `credits.balance`, and clickable output URLs upon completion.

## References

- [references/canvas-invariants.md](references/canvas-invariants.md) (MCP: `get_skill("mcp:flowwall-canvas-architect/canvas-invariants")`) — Non-obvious server invariants (`share_prompts`, UI-only nodes, `upscale_image` trap, revision locks).
- [references/llm-living-workflows.md](references/llm-living-workflows.md) (MCP: `get_skill("mcp:flowwall-canvas-architect/llm-living-workflows")`) — Living `llm` canvas topologies and copy-ready meta-prompt templates.
