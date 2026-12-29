---
name: flowwall-asset-bridge
description: Ingest local workspace media, text/document files, and public HTTPS links into FlowWall MCP reliably, converting text/document formats straight into editable canvas text nodes and pre-inspecting/compressing oversized media before upload. Use when the user supplies local images, videos, audio, or text/document files (.txt, .md, .docx, .pdf, .srt, .json, .csv, .yaml, .html, .rtf, .xlsx, .pptx, .odt, .epub, code files), shares a public URL, or hits reference_asset_rejected. Do NOT use for generating new AI media from scratch, uploading files larger than 200 MB uncompressed without transcoding, or importing private/localhost URLs directly.
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp), Python 3 stdlib for helper scripts, and optional ffmpeg/ffprobe for local transcoding or trimming
metadata:
  author: flowwallai
  version: "0.2.2"
---

# FlowWall Asset Bridge

Get local and remote media into FlowWall safely on the first attempt — compress or trim non-compliant inputs locally instead of blindly rejecting them, upload without auth-header traps, and wire assets onto the canvas as true `@name` source nodes.

## When to Use vs. When NOT to Use

- **Use this skill** whenever bringing user-provided files (local workspace paths, chat attachments, or public HTTPS URLs) into FlowWall, reusing prior assets (`list_my_assets` / `list_my_generations`), or recovering from `reference_asset_rejected`.
- **Do NOT use this skill** for creating brand-new AI assets from text (use `flowwall-director-craft` + `flowwall-canvas-architect`) or for importing localhost/private-network URLs via `import_asset` (upload local files through Route 2 instead).

## Live Server Knowledge & Updates

1. Query live model limits via `get_node_kind_details(kind, model)` and always pass `for_model` to `import_asset`, `confirm_asset_upload`, or `open_upload_panel`.
2. *(Local installs only)* If an MCP response announces a newer `recommended_skills_version` than `0.2.2`, finish your turn and ask before updating local skills.

---

## 1. Choose the Right Ingestion Route

1. **Public HTTPS Media or Document URL -> `import_asset(url, filename?, for_model=..., flow_id=...)`**
   - Costs `0 credits`. Server fetches public HTTPS URLs only (max 3 redirects; rejects private/loopback IPs and bare HTML web pages).
   - Media URLs enter the user's asset library (`200 MB` max). Direct text/document file URLs (`.txt`, `.md`, `.docx`, `.pdf`, `.srt`, `.vtt`, `.json`, `.csv`, `.yaml`, `.html`, `.rtf`, `.xlsx`, `.pptx`, `.odt`, `.epub`, code files, `20 MB` max) convert directly into editable canvas `text` nodes when `flow_id` is passed (otherwise return a staged `flowwall-text://...` URL for `add_nodes`).
   - **Pacing**: When importing multiple public URLs, dispatch sequentially (at most 1–2 concurrent `import_asset` calls with ~2s spacing) rather than firing a large parallel burst, honoring `retry_after` if `generation_rate_limited` is returned.
2. **Readable Local Workspace File(s) -> Pre-Check + Relay Upload**
   - **Check existing assets first** (`list_my_assets`) for media or a local batch cache so identical files are not uploaded repeatedly.
   - **Pre-inspect and prepare locally** if needed for media (Section 2).
   - Call `request_asset_upload(files=[{"filename": "<basename.ext>"}, ...])` — **at most 10 files per call**, basenames only (supports both media and text/document files).
   - POST each file to its returned `upload_url` as `multipart/form-data` under form field `"file"`, using native Python `urllib`/HTTP client, `curl.exe -F "file=@<path>" "<upload_url>"`, or optional `python scripts/relay_upload.py` (when installed locally).
   - **CRITICAL AUTH & SHELL GUARDRAILS**:
     - **NEVER send an `Authorization` header or cookies** to `upload_url` — the single-use ticket is embedded in the URL (`15-minute` TTL, consumed on first attempt).
     - **NEVER use PowerShell's bare `curl` alias** (`Invoke-WebRequest`) for multipart uploads on Windows.
     - If any POST fails mid-flight, request a **fresh ticket** via `request_asset_upload`; consumed tickets cannot be retried.
   - Call `confirm_asset_upload(items=[{"staging_key": ..., "filename": ...}, ...], for_model=..., flow_id=...)` in the desired order (`0 credits`). Passing `flow_id` converts uploaded text/document files straight into editable `kind="text"` nodes on that canvas without copying long text through chat output.
3. **Chat-Only Media or Sandbox-Blocked Files -> `open_upload_panel(accept, for_model, note, flow_id)`**
   - If the host does not give you readable local bytes or outbound network access, call `open_upload_panel` (`accept="text"` for scripts/documents, or `"auto"` for mixed batches; pass `flow_id` so uploaded text files turn straight into canvas `text` nodes). For media when cards cannot render, share `assets_page_url` and fetch URLs via `list_my_assets`.

---

## 2. Proactive Pre-Upload Compliance & Non-Destructive Prep

Do **NOT** reject an oversized reference video or incompatible file outright when local `ffmpeg`/`ffprobe` or Python tools can make it compliant.

### Golden Rule: NEVER Mutate User Originals
Write all transcoded, resized, or trimmed outputs into a temporary folder (default `.flowwall-tmp/`) while preserving the original file untouched.

### Inspection & Remediation Workflow
Run `ffprobe` / `ffmpeg` directly writing copies into `.flowwall-tmp/` (or use the optional `scripts/media_prep.py` shortcut when the local `flowwall-mcp` skill pack is present):

1. **Query live target limits first**: Call `get_node_kind_details(kind, model)` (or read `model_limits` from an earlier `for_model` error). Relay ceiling is always `200 MB`.
2. **Probe local file**: Run `ffprobe -v quiet -print_format json -show_format -show_streams "<path/to/file>"` (or `python scripts/media_prep.py probe "<path/to/file>"`).
3. **Remediate automatically by media type**:
   - **Video too large (>200 MB or over model MB cap), unsupported codec, or FPS out of range**: Transcode to `.flowwall-tmp/<stem>_prep.mp4` (`ffmpeg -y -i "<in>" -c:v libx264 -pix_fmt yuv420p -c:a aac -movflags +faststart` with scaling/fps cap matching `model_limits`; or `python scripts/media_prep.py prepare "<in>" --kind video --max-mb 180 --max-width 1920 --max-fps 30 --apply`).
   - **Reference video longer than the target model allows**: Tell the user the target model's limit, confirm which segment matters (or propose trimming vs. routing the full video into a video-capable canvas `llm` node first), then trim cleanly (`ffmpeg -y -ss <start> -i "<in>" -t <max_duration> ...` into `.flowwall-tmp/`, or `--start` + `--max-duration` with `media_prep.py`).
   - **Image oversized, extreme aspect, unsupported container (e.g., HEIC/BMP), or alpha conflict**: Resize/convert cleanly to PNG/JPEG in `.flowwall-tmp/`; flatten transparency (`--flatten-alpha-bg "#FFFFFF"`) only when `model_limits` rejects alpha.
   - **Voice-cloning or reference audio over duration or unsupported format**: Convert cleanly to WAV/MP3 (`--kind audio`) and trim to the clearest single-speaker window matching the model bounds.
4. **Self-Healing Retry**: If `confirm_asset_upload(for_model=...)` still reports `fits_model: false`, re-encode to those exact returned `model_limits` in `.flowwall-tmp/`, call `request_asset_upload` for a fresh ticket, upload, and re-confirm.

---

## 3. Text & Document Files -> Direct Canvas `text` Nodes

Upload scripts, briefs, lyrics, subtitles (`.srt`/`.vtt`), Markdown, JSON, CSV, YAML, HTML, RTF, DOCX, PPTX, XLSX, ODT, EPUB, readable PDFs, or source code files directly instead of pasting megabytes of text into tool calls:

- **Direct placement**: Pass `flow_id` to `confirm_asset_upload` (or `import_asset` / `open_upload_panel`) to create editable `kind="text"` nodes straight on that canvas and receive their normalized `@name` handles (`text_nodes` / `name`). Optional `title` on `confirm_asset_upload` items or `import_asset` overrides the filename-derived title.
- **Deferred placement**: Without `flow_id`, `confirm_asset_upload` and `import_asset` return a staged `flowwall-text://...` URL (kept server-side, never polluting the media asset library). Pass it to `add_nodes` with `kind="text"` and `asset_url=<url>` to materialize the node later with zero copy cost.
- **Limits & formats**: Max `20 MB` raw file size, `200,000` characters per node (truncated cleanly with `truncated: true` if longer). Binary archives (`.zip`/`.rar`/`.7z`), legacy binary Office (`.doc`/`.xls`/`.ppt`), executables, and scanned image-only PDFs with no selectable text are rejected with clear guidance.

## 4. Materialize Media as `@name` Canvas Source Nodes (Never Trap Assets)

Downstream prompts can only `@name` an uploaded media asset when it exists as a **source node** (not bare `reference_image_urls`):

1. Call `add_nodes` with `kind="image" | "video" | "audio"`, `asset_url=<confirmed_url>`, and a short single-token `title` (following `flowwall-canvas-architect` Rule C).
2. Read back normalized `nodes[].name` (or `prompt_bindings`) from the response, wire the source node into downstream handles (`referenceImages`, `startFrame`, `video`, `audio`, `referenceVideos`), and cite `@<exact-name>` in prompts.

## Optional Local Helper Scripts (If Installed Locally)

- `scripts/relay_upload.py` — Zero-dependency Python 3 stdlib uploader for single/batched tickets (never sends `Authorization`).
- `scripts/media_prep.py` — Zero-dependency Python 3 stdlib `ffprobe`/`ffmpeg` planner and non-destructive runner.
