# Editing & Export Reference (Track A Local FFmpeg vs. Track B Canvas)

---

## Track A: Unattended Local FFmpeg Finishing Patterns

When assembling cloud-generated `output_url` clips locally (after downloading into `.flowwall-tmp/assets/`), keep originals intact and write final outputs to an explicit `deliverables/` folder.

### 1. Normalize & Concatenate Multi-Shot Clips (Consistent FPS / SAR / Audio)
When combining clips from mixed models (or silent clips + audio clips), normalize timestamps, resolution, pixel format (`yuv420p`), and frame rate before concatenating, or use the `concat` filter across inputs so stream parameters match cleanly.

### 2. Separate-Track Voiceover + Ducked BGM Mixing
Mix narration (`[1:a]`) cleanly over music (`[2:a]`) so speech stays intelligible:
```bash
ffmpeg -y -i visual_concat.mp4 -i narration.mp3 -i bgm.mp3 \
  -filter_complex "[2:a]volume=0.28,aloop=loop=-1:size=2e+09[bgm];[bgm][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=300[ducked];[1:a][ducked]amix=inputs=2:duration=first:dropout_transition=2[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest mixed.mp4
```
*(Adjust `bgm` volume or skip `aloop` when BGM duration matches picture length; add `-af loudnorm` on final narration if multiple TTS segments vary in gain.)*

### 3. Subtitle Burn-In from SRT
```bash
ffmpeg -y -i mixed.mp4 -vf "subtitles=captions.srt:force_style='FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=36'" -c:v libx264 -crf 18 -c:a copy final_subtitled.mp4
```

---

## Track B: In-Canvas Atomic Timeline Edits & Export State Machine

### 1. Concurrency-Safe Edit Protocol
1. Call `get_edit_project(flow_id)` (or `inspect_nodes(flow_id, [comp_id], include=["timeline", "versions"])`). Record `revision`, `work_id`, `track_id`, and `clip_id`.
2. Build a `CompositionPatch` and submit via `apply_video_edit(flow_id, work_id, expected_revision, request_id, edit)`:
   - Always generate a fresh unique `request_id` per distinct edit intent, and **reuse the exact same `request_id`** if retrying a network/timeout error (server enforces idempotency via `request_conflict`).
   - Reorder base sequence via `order`, cut/duplicate/insert via `operations` (`split`, `duplicate`, `insert`), and tune per-clip `trim_start_seconds`, `trim_end_seconds`, `speed`, `volume`, `fade_in_seconds`, `keyframes`, etc.
   - Move overlapping BGM/SFX clips onto `track_id: "new"`.
3. Overlay layers (`set_composition_overlay`):
   - At most **3 overlay layers** total, of which at most **2 may be video layers**.
   - Clips on the same `layer_id` cannot overlap in time.
   - Full-frame transparent animations omit `size`; corner logos typically use `position="top-right"`, `size=0.12..0.18`.

### 2. Preview & Export State Machine (`export_video` / `get_export_status`)
1. Call `preview_video_edit(flow_id, node_id, expected_revision, times=...)` (`0 credits`) to inspect temporary playback links without triggering an export.
2. Call `export_video(flow_id, node_id)` **ONCE** when a rendered MP4 file is needed:
   - If `status == "completed"` and `mode == "up_to_date"`, the existing `video_url` is already fresh (`0 credits`).
   - If `status == "awaiting_local_export"`, **do NOT re-submit `export_video`**. Share `local_export_url` in text-only clients (or let the GUI export card execute in the user's open browser), and poll `get_export_status(flow_id, node_id, run_id=...)` until `status == "completed"` with `matches_current_edit == true`.
   - Only the user can approve switching a failed local browser export to a quoted cloud render inside the export prompt.
