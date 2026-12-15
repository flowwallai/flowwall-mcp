# Example: E-Commerce Multi-SKU Batch Video Pipeline

This sanitized walkthrough demonstrates how all six FlowWall P0 skills collaborate to turn a product CSV (`skus.example.csv`) into finished vertical promo videos.

## End-to-End Flow

1. **Preprocess & Upload Product Photos (`flowwall-asset-bridge`)**
   - Probe each `product_image` with `media_prep.py` against the target video model limits.
   - Upload cleanly via `request_asset_upload` -> `relay_upload.py` -> `confirm_asset_upload(for_model=...)` and cache URLs in `batch-manifest.json`.
2. **Build & Verify Golden Master Canvas (`flowwall-director-craft` + `flowwall-canvas-architect` + `flowwall-audio-voice-studio`)**
   - Establish one shared `style-anchor` (`image` node) defining warm editorial studio lighting.
   - Build a living 1-to-1 `llm` prompt compiler reading `@product` + `@style-anchor` + row `hook_brief`, feeding a `video` node (`references` mode) and a `tts` narration node (`eleven_v4` / `eleven_v4_turbo` + top-level `voice`) plus a `music` node (`lyrics="Off"`).
   - Inspect the `llm` output with `read_node_output`, verify the first pilot SKU (`estimate_run_cost` -> `run_nodes`), and confirm visual + audio quality.
3. **Solidify & Batch Produce (`flowwall-batch-factory`)**
   - Initialize the local ledger:
     ```bash
     python ../../skills/flowwall-batch-factory/scripts/validate_manifest.py \
       --init-from-csv skus.example.csv \
       --out batch-manifest.json \
       --id-col sku_id \
       --mode lanes
     ```
   - Replicate lanes safely (`add_nodes(..., share_prompts=False, client_ref=...)`) or publish a private template (`publish_template`), quote the remaining items, and dispatch in chunks via `run_nodes(scope="selected")`.
4. **Unattended Finishing (`flowwall-hybrid-finishing` — Track A)**
   - Download completed cloud `video` (plus optional DetailX `video_upscale`) and `tts`/`music` URLs locally.
   - Run local FFmpeg assembly for consistent framing, ducked BGM under narration, and crisp SRT captions into `deliverables/<sku_id>_final.mp4`.
