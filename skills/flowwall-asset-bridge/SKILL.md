---
name: flowwall-asset-bridge
description: Ingest local workspace files and public HTTPS media into FlowWall MCP reliably, pre-inspecting and non-destructively compressing or trimming oversized references before upload, then materializing assets as @name canvas source nodes. Use when the user supplies local images, videos, or audio files, shares a public media URL, or hits reference_asset_rejected. Do NOT use for generating new AI media from scratch, uploading files larger than 200 MB uncompressed without transcoding, or importing private/localhost URLs directly.
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp), Python 3 stdlib for helper scripts, and optional ffmpeg/ffprobe for local transcoding or trimming
metadata:
  author: flowwallai
  version: "0.1.0"
---

# FlowWall Asset Bridge

Get local and remote media into FlowWall safely on the first attempt — compress or trim non-compliant inputs locally instead of blindly rejecting them, upload without auth-header traps, and wire assets onto the canvas as true `@name` source nodes.

## When to Use vs. When NOT to Use

- **Use this skill** whenever bringing user-provided files (local workspace paths, chat attachments, or public HTTPS URLs) into FlowWall, reusing prior assets (`list_my_assets` / `list_my_generations`), or recovering from `reference_asset_rejected`.
- **Do NOT use this skill** for creating brand-new AI assets from text (use `flowwall-director-craft` + `flowwall-canvas-architect`) or for importing localhost/private-network URLs via `import_asset` (upload local files through Route 2 instead).

## Live Server Knowledge & Update Discipline

1. Always verify target model input limits dynamically via `get_node_kind_details(kind, model)` and pass `for_model` to `import_asset`, `confirm_asset_upload`, or `open_upload_panel`. Never rely on memorized pixel, duration, or size limits.
2. If any FlowWall MCP response reports a `recommended_skills_version` or `latest_skills_version` higher than `metadata.version` (`0.1.0`), finish your response and ask the user before updating local skills.

---

## 1. Choose the Right Ingestion Route

1. **Public HTTPS Media URL -> `import_asset(url, filename?, for_model=...)`**
   - Costs `0 credits`. Server fetches public HTTPS URLs only (max 3 redirects, max 200 MB; rejects private/loopback IPs).
2. **Readable Local Workspace File(s) -> Pre-Check + Relay Upload**
   - **Check existing assets first** (`list_my_assets`) or a local batch cache so identical files are not uploaded repeatedly.
   - **Pre-inspect and prepare locally** if needed (Section 2).
   - Call `request_asset_upload(files=[{"filename": "<basename.ext>"}, ...])` — **at most 10 files per call**, basenames only.
   - POST each file to its returned `upload_url` as `multipart/form-data` under form field `file`, using **`scripts/relay_upload.py`** (or an equivalent raw HTTP POST).
   - **CRITICAL AUTH & SHELL GUARDRAILS**:
     - **NEVER send an `Authorization` header or cookies** to `upload_url` — the single-use ticket is embedded in the URL (`15-minute` TTL, consumed on first attempt).
     - **NEVER use PowerShell's bare `curl` alias** (`Invoke-WebRequest`) for multipart uploads on Windows. Use `python scripts/relay_upload.py`.
     - If any POST fails mid-flight, request a **fresh ticket** via `request_asset_upload`; consumed tickets cannot be retried.
   - Call `confirm_asset_upload(items=[{"staging_key": ..., "filename": ...}, ...], for_model=...)` in the desired order (`0 credits`).
3. **Chat-Only Images or Sandbox-Blocked Files -> `open_upload_panel(accept, for_model, note)`**
   - If the host does not give you readable local bytes or outbound network access, call `open_upload_panel` (or share its fallback `assets_page_url`), wait for the user to finish uploading, and fetch URLs via `list_my_assets`.

---

## 2. Proactive Pre-Upload Compliance & Non-Destructive Prep

Do **NOT** reject an oversized reference video or incompatible file outright when local `ffmpeg`/`ffprobe` or Python tools can make it compliant.

### Golden Rule: NEVER Mutate User Originals
Write all transcoded, resized, or trimmed outputs into a temporary folder (default `.flowwall-tmp/`) while preserving the original file untouched.

### Inspection & Remediation Workflow
1. **Query live target limits first**: Call `get_node_kind_details(kind, model)` (or check `model_limits` returned by an earlier `for_model` check). Relay ceiling is always `200 MB`.
2. **Probe local file**: Run:
   ```bash
   python scripts/media_prep.py probe "<path/to/file>"
   ```
3. **Remediate automatically by media type**:
   - **Video too large (>200 MB or over model MB cap), unsupported codec, or FPS out of range**: Plan and apply transcode to standard H.264/AAC MP4 within target FPS and resolution:
     ```bash
     python scripts/media_prep.py prepare "<path/to/video.mov>" --kind video --max-mb 180 --max-width 1920 --max-fps 30 --apply
     ```
   - **Reference video longer than the target model allows**: Tell the user the target model's duration limit, confirm which segment matters (or propose trimming to the opening/core action window vs. routing the full video to a video-capable canvas `llm` node for analysis first), then trim cleanly with `--start` and `--max-duration`:
     ```bash
     python scripts/media_prep.py prepare "<path/to/long.mp4>" --kind video --start 0 --max-duration 15 --apply
     ```
   - **Image oversized, extreme aspect, unsupported container (e.g., HEIC/BMP), or alpha conflict**: Resize within pixel bounds and convert to clean PNG/JPEG. Only flatten transparent background (`--flatten-alpha-bg "#FFFFFF"`) when preparing a reference for a video model whose `model_limits` warns against transparent PNGs; keep alpha intact for stickers/overlays.
   - **Voice-cloning or reference audio in non-standard format or over duration**: Convert cleanly to WAV/MP3 (`--kind audio`) and trim to the clearest single-speaker window matching the target model's duration range.
4. **Self-Healing Retry**: If `confirm_asset_upload(for_model=...)` still reports `fits_model: false` with exact `model_limits`, run `media_prep.py prepare ... --apply` against those exact limits, call `request_asset_upload` for a fresh ticket, upload, and re-confirm.

---

## 3. Materialize as `@name` Canvas Source Nodes (Never Trap Assets)

Returning an uploaded `url` is only half the job. Downstream nodes and prompts can **only** `@name` a media asset if it exists as a **source node** on the canvas:

1. Call `add_nodes` with `kind="image" | "video" | "audio"`, `asset_url=<confirmed_url>`, and a short concrete `title` (e.g., `hero-bag`, `ref-clip`, `voice-sample`).
2. Read back the normalized `nodes[].name` from the `add_nodes` response.
3. Wire that source node's output edge into downstream generators (`referenceImages`, `startFrame`, `video`, `audio`, `referenceVideos`) and reference it in prompts strictly as `@<exact-name>`.
4. Avoid attaching uploaded URLs solely inside `reference_image_urls` unless the asset is strictly a single-node throwaway reference that will never be `@`-mentioned or reused downstream.

## Local Helper Scripts

- `scripts/relay_upload.py` — Zero-dependency Python 3 stdlib uploader for single or batched `request_asset_upload` tickets (enforces no `Authorization` header).
- `scripts/media_prep.py` — Zero-dependency Python 3 stdlib media probe + non-destructive `ffmpeg` preparation planner/runner.
