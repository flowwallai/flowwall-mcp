# Batch Production Manifest Specification (`batch-manifest.json`)

Persist every multi-row FlowWall production batch in a local JSON ledger so session restarts, tool timeouts, or context compaction never lose `run_id`s or trigger duplicate runs.

---

## Schema Structure

```json
{
  "schema_version": "1.0",
  "campaign": "winter-launch-2026",
  "mode": "template",
  "flow_id": "flow-uuid-here",
  "template_id": "tpl-uuid-optional",
  "updated_at": "2026-12-15T12:00:00+00:00",
  "assets_cache": {
    "assets/sku01.png": "https://www.flowwall.ai/.../sku01.png"
  },
  "rows": [
    {
      "row_id": "SKU-001",
      "status": "completed",
      "inputs": {
        "product_name": "Ceramic Pour-Over Kettle",
        "product_image": "assets/sku01.png",
        "hook_brief": "Matte black kettle pouring steaming water at dawn.",
        "target_aspect": "9:16",
        "voice_language": "en"
      },
      "uploaded_assets": {
        "product_image": "https://www.flowwall.ai/.../sku01.png"
      },
      "flow_id": "flow-uuid-here",
      "target_node_ids": ["node-id-1"],
      "entry_node_id": "node-id-1",
      "run_id": "run-uuid-here",
      "output_urls": {
        "video": "https://.../clip.mp4",
        "audio": "https://.../vo.mp3"
      },
      "local_deliverable": "deliverables/SKU-001_final.mp4",
      "credits_spent": 0,
      "error": null
    }
  ]
}
```

---

## Row Status Lifecycle

| Status | Meaning | Recovery Rule on Session Resume |
| :--- | :--- | :--- |
| `pending` | Parsed from CSV/input, not yet placed or queued. | Upload missing inputs -> add lane -> quote -> dispatch chunk. |
| `uploaded` | Input assets uploaded & materialized on canvas (`target_node_ids` populated), not yet started. | Safe to `estimate_run_cost` and include in next `run_nodes` chunk. |
| `running` | Dispatched via `run_nodes`; **MUST have non-empty `run_id`**. | Poll `get_run_status(flow_id, run_id)` FIRST — NEVER re-submit blindly! |
| `needs_export` | Cloud generation finished; awaiting local FFmpeg assembly or browser `export_video`. | Run Track A FFmpeg script or `export_video` / `get_export_status`. |
| `completed` | All required deliverables generated & verified (`output_urls` / `local_deliverable` present). | Skip completely during retries or resume runs. |
| `failed` | Terminal failure recorded in `error` (and credits auto-refunded server-side). | Inspect error (`blocked_by_content_review` -> switch model; transient -> retry `scope="from_here"`). |

---

## Mandatory Ledger Guardrails

1. **Write-ahead discipline**: Whenever `run_nodes` returns a `run_id`, update every included row in `batch-manifest.json` to `status="running"` and `run_id=<run_id>` **before polling or starting another chunk**.
2. **Orphan detection**: Running `python scripts/validate_manifest.py --validate batch-manifest.json` immediately flags any `running` row missing `run_id` or `flow_id`.
3. **CSV naming convention**: Use stable unique ID columns (`sku_id`, `row_id`, or `id`) so re-imports and status summaries map cleanly across local asset directories and final deliverable filenames.
