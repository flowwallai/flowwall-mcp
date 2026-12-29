# Canvas Invariants & Server Guardrails

Keep these exact server behaviors in mind whenever building or mutating Flow canvases via MCP.

## 1. Collaborative vs. Private Canvases

- **Private canvases** allow full read/write/run/publish operations.
- **Collaborative canvases** (`access_level == "collaborative"`, authoritative state managed in live Yjs collaboration rooms) permit read-only inspection via `get_canvas` and `inspect_nodes`, and **refuse** REST/MCP document overwrites (`409 collaborative_flow_rest_write_forbidden`), template publishing (`collaborative_flow_template_publish_forbidden`), and `run_nodes` without an active client document (`422 collaborative_flow_run_document_required`).
- **Action**: If a mutation hits a collaborative error, explain clearly and ask the user to duplicate the canvas into a private canvas first.
- **Private Canvas Live MCP Lock & User Stop Fence**:
  - While external MCP operates on a private canvas, the open webpage enters live MCP Agent mode (showing a simulated Agent cursor, step-by-step choreography, viewport follow, and a **Stop** button while pausing the webpage's built-in FlowAgent).
  - **`builtin_agent_busy`**: Returned if the webpage's built-in FlowAgent is actively running on the same private canvas. Stop and ask the user to wait for or stop the built-in FlowAgent first.
  - **`user_stopped_mcp_session`**: Returned when the user clicks **Stop** on the canvas bottom control capsule (which also cancels undispatched waiting run steps). Immediately stop issuing further mutations or runs and ask the user for their next instruction; a fresh `get_canvas` read on the user's next turn clears the fence after cooldown.
  - **Session handoff**: The live MCP session stays active across the entire turn (including reads, auxiliary skill/model/voice/asset calls, and `get_canvas_preview`). Call `finish_canvas_session(flow_id)` once (0 credits, emits no chat card) right before sending your final reply when all canvas work for the turn is done, so the webpage immediately releases the live MCP lock instead of waiting for the idle timeout.

## 2. Node Creation Capabilities & Non-Creatable UI Kinds

Query `list_node_kinds()` for the live catalog. Note the UI-derived node distinctions:
- **Creatable via `add_nodes`**:
  - Standard schema kinds (`text`, `llm`, `image`, `video`, `tts`, `music`, `audio_generation`, `layer_split`, `video_editing`, `video_clip`, `video_upscale`, `subtitle`, `svg_animation`, `composition`, `audio`),
  - `edit` (free server-side Pillow crop/rotate/flip/color filter on 1 connected image),
  - `template` (requires `template_id` from `list_templates`),
  - `avatar` (requires `subject_id` from `list_subjects`, optional `subject_style_id`),
  - Group frames via `group_nodes` / `ungroup_nodes` (not `add_nodes`).
- **NOT creatable via MCP** (`creatable: false`): `grid_split`, `annotate`, `sfx`. They can appear when reading user-built canvases, and existing `grid_split`/`annotate` nodes can run if already configured in the UI, but MCP cannot create them from scratch.

## 3. `add_nodes` Edge Cases (`share_prompts`, `client_ref`, Auto-Layout)

- **`share_prompts` (default `true`)**: When 3+ newly added nodes share the exact same `prompt`, the server extracts it into one shared `text` node; up to 4 identical leaf `image` nodes with nothing downstream collapse into one `image` node with `count=N`.
  - **When building parallel reusable lanes or batch templates**, explicitly pass `share_prompts=False` so node counts and IDs stay strictly 1-to-1 with your manifest.
- **`client_ref` replayability**: Pass a deterministic `client_ref` per node in `add_nodes` so retrying a timed-out call returns the existing node cleanly instead of duplicating nodes.
- **Auto-layout vs. explicit coordinates**: Always omit `x`/`y` on multi-node or wired `add_nodes` batches so server topological column placement (and live browser viewport anchoring when the canvas is open) lays out every column, sibling grid, and group frame without overlap. Explicit `x`/`y` on `add_nodes` is only honored for single standalone un-wired node drops; use `move_nodes` for exact post-build repositioning.
- **Move grouped blocks via the group ID**: Passing a `group` node ID to `move_nodes` (or `update_nodes` with `x`/`y`) automatically translates the group frame and all its member nodes together by `(dx, dy)` while preserving internal layout (including grid groups). Never move grouped member nodes one by one when repositioning a group.
- **`arrange_canvas` restraint**: By default `arrange_canvas(flow_id)` only tidies your recent MCP batch; pass `node_ids` (node or group IDs) for targeted tidying, or `whole_canvas=True` **only** if the user asks to rearrange the entire canvas (it moves user-placed nodes).

## 4. `update_nodes` & Optimistic Concurrency

- Always read `revision` from `get_canvas` / `inspect_nodes` and pass `expected_revision` on `update_nodes` (and `apply_video_edit`) when applying edits derived from a prior read (`revision_conflict` protects user browser edits).
- **Control clamping on model switch**: Changing `model` on an existing node automatically clamps incompatible `controls` (such as unsupported aspect ratios) to the new model's valid set. Always verify controls afterward if exact values matter.
- **No in-place `asset_url` replacement yet**: `NodeUpdateSpec` updates `prompt`, `model`, `title`, `controls`, `voice`, `output_text`, `width`, `height`, `auto_size`, `reference_image_urls`, `selected_resource_id`, `selected_resource_index`, `subtitle_cues`, `animation_media`, `composition`, and `replace_clip_source` — it does not swap a source node's `asset_url` in place. When changing a source node's uploaded file, create a new source node with `add_nodes(kind=..., asset_url=...)`, rewire downstream (or use `replace_clip_source` on a `composition`), and clean up the unused source node carefully without creating `@name` suffix collisions.
- **Resizable `text` & `llm` card sizing**: Only `text` (`220..960 x 150..960`) and `llm` (`320..960 x 256..1040`) accept `width`/`height` on `add_nodes`/`update_nodes` (other kinds reject with `invalid_node_size`; out-of-range positive values are clamped with a warning). `add_nodes` automatically sizes long `text` nodes to fit their content cleanly; on existing `text` nodes, pass `auto_size=True` (mutually exclusive with explicit `width`/`height`) in `update_nodes` to auto-fit to current text. Growing a card automatically reflows its auto-layout batch or pushes neighboring/connected nodes right/down and recomputes group frames, returning shifted positions in `repositioned`.
- **`text` vs. `llm` vs. `subtitle` text updates**:
  - Update `text` nodes via `output_text` or `prompt`.
  - Never set `output_text` on `llm` nodes (run them) or `subtitle` nodes (fix recognized wording with `subtitle_cues` to preserve timestamps, or connect a `text` node to `subtitle` for exact user-authored SRT).
- **LLM derived text slots (`export` handle + `controls.llmAutoTextNodes`)**:
  - Each `llm` node has two output handles: `output` (the node's own `outputText`) and `export` (connects up to **10** derived `text` nodes).
  - Wiring `llm.export -> text` binds that `text` node as a fixed output slot (`node.export_source`) and turns `llmAutoTextNodes="on"`; wiring `llm.export -> generator.prompt` auto-inserts a named derived `text` node in between (returned in `inserted_nodes`).
  - Auto-created derived `text` nodes follow the shared canvas sizing and sibling auto-layout engine: explicit content-fitted dimensions (preventing vertical overflow), 200px column gap, 96px gap between cards, 1–3 stacked in one column, and 4–10 automatically packed into a tidy multi-column grid (2×2 / 3×2 / 4×2 / 3×3 / 4×3) avoiding existing canvas obstacles (manually dragged nodes keep their user-chosen position).
  - `get_canvas`, `inspect_nodes`, `get_run_status`, and `read_node_output` expose `derived_text_nodes` on `llm` nodes and `node.export_source` on derived `text` nodes.
  - Calling `disconnect_nodes` on an export edge or `delete_nodes` on the source `llm` automatically detaches `node.export_source` on surviving derived `text` nodes while preserving their text.

## 5. Non-Executing Tools & Card Deduplication

- **`upscale_image` does NOT run enhancement**: It only builds a prefilled website confirmation link (`awaiting_user_confirmation`, `0 credits`). Never tell the user an image is queued for enhancement after calling `upscale_image`. For automated pipelines, use `image` generation models or `video_upscale` (DetailX).
- **Avoid double cards in GUI hosts**: Tools with rich widgets (`explore_flowwall`, `run_nodes`, `get_canvas_preview`, `estimate_run_cost`, `import_asset`, `confirm_asset_upload`, `list_my_assets`, `list_my_generations`, `generate_image`, `generate_video`, `upscale_video`, `export_video`, `preview_video_edit`, `get_credit_balance`) emit a **brand-new card per call**. Poll via `get_run_status`, `get_generation_status`, and `get_export_status` — they intentionally emit zero cards.

## 6. User-Facing Communication Hygiene

- Never expose raw internal IDs (`flow_id`, `node_id`, `run_id`, `revision`) or MCP tool names in plain creator replies — refer to canvases by name and nodes by title or purpose.
- Always state credit estimates before paid runs and actual `credits.spent` + remaining balance after completion.
