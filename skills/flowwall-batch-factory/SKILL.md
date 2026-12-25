---
name: flowwall-batch-factory
description: Turn a verified FlowWall workflow into a repeatable, crash-recoverable batch production pipeline — solidifying reusable templates or explicit multi-lane graphs, running sample-first cost gates, chunking runs safely under concurrency/rate limits, tracking state in a durable local batch-manifest.json ledger, and handing off to headless local finishing. Use when producing 2+ variations, running SKU/CSV spreadsheets, or resuming partial batches. Do NOT use for designing a brand-new workflow from scratch (flowwall-director-craft + flowwall-canvas-architect) or one-off single clips.
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp) and Python 3 stdlib for scripts/validate_manifest.py
metadata:
  author: flowwallai
  version: "0.1.9"
---

# FlowWall Batch Factory

Scale one proven creative workflow into 10–100+ consistent outputs without duplicate charges, silent prompt collapsing, context-loss amnesia, or rate-limit crashes.

## When to Use vs. When NOT to Use

- **Use this skill** after a golden master workflow is proven (or when the user already has a template or CSV/JSON batch of inputs) and wants repeatable multi-item production.
- **Do NOT use this skill** to design the first creative treatment (`flowwall-director-craft`) or wire up a brand-new single workflow (`flowwall-canvas-architect`), and NEVER publish or run batch mutations on collaborative shared canvases (`access_level == "collaborative"`).

## Live Server Knowledge & Updates

1. Always check live batch costs with `estimate_run_cost` or `estimate_template_cost` against `get_credit_balance()` before dispatching paid runs.
2. *(Local installs only)* If an MCP response announces a newer `recommended_skills_version` than `0.1.9`, finish your turn and ask before updating local skills.

---

## 1. Golden Master -> Solidification Architecture

Before scaling, verify **one complete pilot flow** (ideally using living canvas `llm` nodes from `flowwall-canvas-architect` so prompts automatically adapt to each row's inputs). Then choose Route A or Route B:

### Route A: Published Private Template (`publish_template` -> Parallel `template` Nodes)
Use when pipeline topology, models, and node controls stay fixed across every batch item and only slot inputs (`resource`, `prompt`, `references`) vary:
1. Confirm every chosen output node on the master flow already has a completed result (`template_output_without_result` rejects empty outputs) and contains no nested `template` nodes (`template_nesting_unsupported`).
2. Call `publish_template(flow_id, title, outputs, inputs, description, tags)`. This copies the selected subgraph cleanly into a separate private template-source canvas without freezing your working canvas.
3. Call `list_templates` to confirm exact input slot keys (`inputs[].key`), then build a dedicated batch canvas containing N parallel `[input nodes] -> [template host node]` lanes.
4. **Watch these template boundaries**:
   - Re-running the **same** `template` host node clears its previous host output (`clear_ran_template_host_outputs`), so keep 1 host node per batch row on the batch canvas rather than overwriting one slot sequentially.
   - If step 4 inside a template fails, retrying runs the template cleanly from its internal graph; use Route B when you need granular per-step resume (`scope="from_here"`) or per-row control/voice overrides.

### Route B: Explicit Replicated Lanes (`add_nodes(..., share_prompts=False, client_ref=...)`)
Use when rows require per-item control changes (different `aspect`, `duration`, `voice`), custom `llm` variations, or step-level recovery (`scope="from_here"`):
- **MANDATORY**: Pass `share_prompts=False` on `add_nodes` so identical prompts or leaf `image` nodes across lanes are NEVER merged/collapsed by the server.
- Pass deterministic `client_ref` values (e.g., `<batch_id>-<row_id>-shot1`) so network retries stay 100% idempotent.
- **Rotate batch canvases per campaign** (e.g., `Batch - 2026-12-Campaign`) rather than mutating one node 500+ times, staying safely clear of per-node variant history ceilings.

---

## 2. Mandatory Batch Execution Protocol

### Step 1 — Pre-Upload & Deduplicate All Row Assets
Use `flowwall-asset-bridge` (pre-prep into `.flowwall-tmp/`, `request_asset_upload` in batches <=10 + `confirm_asset_upload(for_model=...)`) to ingest every unique local/URL asset once, caching `local_path -> uploaded_asset_url` inside your batch ledger.

### Step 2 — Initialize Durable Local Ledger (`batch-manifest.json`)
Because FlowWall MCP currently does not expose remote run-listing or run-cancellation tools, **context compaction or connection drops can lose active `run_id`s unless persisted locally**.
- Create `batch-manifest.json` from the row schema in [references/batch-manifest-spec.md](references/batch-manifest-spec.md) (MCP: `get_skill("mcp:flowwall-batch-factory/batch-manifest-spec")`); if the local `flowwall-mcp` skill pack is installed, you can bootstrap and validate via `python scripts/validate_manifest.py --init-from-csv inputs.csv --out batch-manifest.json --id-col sku_id` and `--validate batch-manifest.json`.
- **Invariant**: Update `batch-manifest.json` immediately **after `add_nodes`** (`flow_id`, `target_node_ids`) and **immediately after every `run_nodes`** (`run_id`, `status="running"`), then again upon terminal completion (`output_urls`, `credits_spent`).

### Step 3 — Pilot-1 & Full-Batch Cost Gate
1. Run **Row 1 only** (or 1 draft preview) and inspect outputs with the user.
2. Call `estimate_run_cost` on the remaining selected batch nodes (`scope="selected"`) and compare against `get_credit_balance()`. Do NOT start paid batch chunks until approved.

### Step 4 — Paced & Concurrency-Safe Chunked Dispatch
- **NEVER emit parallel burst calls in a single turn**: Firing 3+ parallel `generate_image`, `generate_video`, `upscale_video`, `generate_speech`, `generate_music`, `chat_llm`, `import_asset`, or separate `run_nodes` calls triggers server pacing (`generation_rate_limited`) and in-flight caps (`generation_concurrency_limit_reached`).
- **Batch node placement cleanly**: Materialize multiple lanes onto the batch canvas in consolidated `add_nodes` calls (or space per-row `add_nodes` calls sequentially) rather than flooding dozens of parallel canvas mutations.
- **Pack 4–6 lanes inside ONE `run_nodes` call per chunk** using `scope="selected"` and `selected_node_ids=[...]` (pointing `node_id` at an active selected node), rather than firing N back-to-back `run_nodes` calls:
  - Within a single `run_nodes`, server workers automatically stagger dispatch waves (~1.5s spacing per pair) and queue intra-run parallelism safely within your concurrency limit (`concurrency: {active, limit}`).
  - Wait for the active chunk to reach a terminal state and leave a **~2s inter-chunk pause** before dispatching the next chunk so pending + processing tasks drain cleanly.
- **Poll sparsely**: UI progress cards refresh automatically; poll `get_run_status(flow_id, run_id)` every **8–10s** for image/audio chunks and **15–30s** for video/upscale chunks until terminal (`completed`, `partial_failed`, `failed`, `cancelled`).
- If `generation_rate_limited`, `generation_concurrency_limit_reached`, or `generation_backlog_high` occurs, pause strictly for the returned `retry_after` seconds — never tight-loop retry.

### Step 5 — Headless Cloud Stop & Local Finishing Split
- **Best for 100% unattended batches**: End cloud execution at server-side headless nodes (`image`, `video`, `video_upscale`, `tts`, `music`, `audio_generation`) and hand completed `output_urls` from `batch-manifest.json` directly to **`flowwall-hybrid-finishing` Track A** (local FFmpeg batch assembly).
- **When canvas `composition` / `svg_animation` export is required**: Finish all cloud generation chunks first, then collect `export_video` (`local_export_url`) tasks cleanly at the end so browser-local export never blocks upstream generation.

### Step 6 — Granular Recovery (No Duplicate Spend)
- **`blocked_by_content_review` on one lane**: Update only that lane's failed node `model` (to an alternate family) or soften prompt wording via `update_nodes`, then rerun ONLY that node downstream (`run_nodes(flow_id, failed_node_id, scope="from_here")`).
- **Transient step failure**: Keep completed lanes untouched; rerun strictly the failed lane from the failed node (`scope="from_here"`), and update `batch-manifest.json`.

## References & Optional Local Helper

- [references/batch-manifest-spec.md](references/batch-manifest-spec.md) (MCP: `get_skill("mcp:flowwall-batch-factory/batch-manifest-spec")`) — Complete JSON schema, row status lifecycle, and CSV mapping guide.
- `scripts/validate_manifest.py` — Optional zero-dependency Python 3 stdlib helper (when installed locally) to bootstrap and validate `batch-manifest.json` ledgers.
