---
name: flowwall-audio-voice-studio
description: Route speech, AI music, dialogue-bearing sound scenes, stem separation, dubbing, custom voice design, and compliant voice cloning on FlowWall MCP without hitting model mismatches. Enforces the three-way audio boundary (TTS vs. music vs. audio_generation dialogue/dubbing/separation), top-level voice binding, and multi-track mixing. Use when adding voiceover, narration, BGM, songs, cloning/designing voices, or dubbing videos. Do NOT use for visual shot direction (flowwall-director-craft) or video timeline/FFmpeg assembly (flowwall-hybrid-finishing).
license: MIT
compatibility: Requires FlowWall Remote MCP (https://www.flowwall.ai/api/mcp)
metadata:
  author: flowwallai
  version: "0.1.0"
---

# FlowWall Audio & Voice Studio

Pick the right audio engine every time, bind voices without field-placement bugs, and avoid paying for failed mismatched audio nodes.

## When to Use vs. When NOT to Use

- **Use this skill** for voiceover, narration, multilingual dialogue, AI music/instrumentals, voice design, instant voice cloning, video dubbing, or stem separation on FlowWall.
- **Do NOT use this skill** alone for visual prompting (`flowwall-director-craft`) or multi-track video/FFmpeg finishing (`flowwall-hybrid-finishing`).

## Live Server Knowledge & Update Discipline

1. Always verify active audio/voice models, character/duration bounds, and input requirements via `list_node_kinds`, `get_node_kind_details`, `list_tts_voices`, and `list_my_voices` at runtime.
2. When using multimodal audio generation models (such as Seed Audio 1.5), load their live prompt specification via `get_skill("system:doubao-audio-prompt-polish")` (or check `list_skills(category="audio")`) before writing prompts.
3. If an MCP response announces a newer `recommended_skills_version` / `latest_skills_version` than `metadata.version` (`0.1.0`), finish your turn and ask the user before running any skill update command.

---

## 1. The Three-Way Audio Routing Boundary (Never Mix These Up)

External agents most commonly fail on audio by sending pure narration or dialogue-free music to the wrong node kind:

| What You Need | Correct Node Kind & Path | Critical Constraints & Avoid-When Rules |
| :--- | :--- | :--- |
| **Clean narration, voiceover, or multilingual speech** | **`tts`** (prefer primary expressive ElevenLabs TTS via `list_node_kinds`, or Turbo tier for drafts/high-speed batches) | Supports inline square-bracket acting tags where documented (no SSML). Set `voice` as a **top-level node field**, not inside `controls`. |
| **Songs, background scores (BGM), or dialogue-free instrumentals** | **`music`** (prefer primary music model from `list_node_kinds`, e.g., ElevenLabs Music) | Set `controls={"lyrics": "Off"}` for pure instrumentals; provide sung words via `controls.lyricsText` or a wired `text` node to `lyrics`; match `duration` to target length or `"Auto"`. |
| **Dialogue-bearing mixed sound scenes, stem separation, or video dubbing** | **`audio_generation`** (e.g., Seed Audio 1.5 with `controls.taskMode`: `"generate"`, `"separate"`, or `"dubbing"`) | **HARD RULE**: In `generate` mode, dialogue-centric models such as **Seed Audio 1.5 require spoken dialogue — they do NOT support dialogue-free instrumental music or pure standalone SFX**. Never route dialogue-free BGM or standard narration here; use `music` for BGM and `tts` for solo narration. In `dubbing` mode, do not pass text lines. |

### Standalone Sound Effects (SFX) Note
- The UI `sfx` kind declared in frontend specs is **not creatable via MCP** and has no server runtime (`creatable: false`).
- For standalone spot SFX, reuse uploaded user audio assets via `flowwall-asset-bridge` or add them locally during Track A FFmpeg finishing (`flowwall-hybrid-finishing`).

---

## 2. Top-Level `voice` Binding Rules (Common Trap)

On `tts` nodes (both `add_nodes` and `update_nodes`):
- **`voice` is a top-level argument/field**, NOT a key inside `controls`.
- **Use exact catalog identifiers** — never pass raw display names or `preset:` strings:
  1. **Public catalog voices**: Call `list_tts_voices(model=..., language=...)` matching the script's language, then pass `elevenlabs:<id>`.
  2. **Saved custom or community voices**: Call `list_my_voices(compatible_model=..., language=...)`, then pass `saved:<id>` or `published:<id>` (note compatibility — ElevenLabs voices cannot run on non-ElevenLabs TTS models and vice versa).
  3. **Ad-hoc canvas reference cloning without occupying a saved slot**: Use the direct-reference cloning model listed under `tts` (verify via `get_node_kind_details("tts")`) wired to an `audio` source node or an `avatar` node's `voice` output.

---

## 3. Custom Voice Design & Compliant Cloning Loops

Always call `list_my_voices()` **before** designing or cloning to inspect current custom voice slots (`slots.elevenlabs_used / elevenlabs_max`) and monthly add/delete operation limits (`elevenlabs_operations.remaining`).

### Workflow A — Voice Design from Description
1. Ask the user for (or confirm with them) `voice_description` (age, tone, accent, pacing; 20–1000 chars) and `preview_text` (100–1000 chars in the target language). Never invent these without user sign-off.
2. Call `design_elevenlabs_voice(voice_description, preview_text)` — generates an audition preview without consuming a voice slot.
3. Poll `get_voice_design_status(design_id)` until completed and share `audio_url` with the user.
4. Only after the user approves the audition, call `save_designed_voice(design_id, name=..., replace_slot=?)` (if slots are full, ask which `slot_index` from `elevenlabs_slots` to replace).

### Workflow B — Compliant Instant Voice Cloning (IVC)
1. **Mandatory Rights Gate**: Explicitly ask the user to confirm they own or hold legal authorization from the speaker BEFORE calling `clone_elevenlabs_voice(..., consent=True)`. Never pass `consent=True` silently (`consent_required`).
2. **Prepare Clean Speech Input**: Upload or ingest clean single-speaker dry speech (`10s–5min`, ideally `1–2min`) using `flowwall-asset-bridge` with `for_model="elevenlabs_voice_clone"`. If the source recording is over-long or in an unsupported format, trim/convert it locally first via `media_prep.py` without modifying the original.
3. Call `clone_elevenlabs_voice(asset_id, name, consent=True, ...)` (`0 credits`, uses 1 slot and 1 monthly operation), then bind the returned `saved:<id>` to `tts` nodes.

---

## 4. Audio-Picture Timing & Mixing Discipline

- **Match Narration Word Count to Video Runtime**: Estimate speaking rate before generating TTS so voiceover does not outrun the visual edit (over-long narration forces tail holds or blank frames in `composition`).
- **Separate Tracks for Simultaneous Sound**:
  - In Flow canvas `composition`: clips placed on the same audio track play **back-to-back**. Always move BGM onto its own track via `track_id: "new"` and lower track/clip `volume` beneath spoken dialogue (`apply_video_edit` / `update_nodes`).
  - In Track A local FFmpeg finishing: mix narration and BGM with separate-track audio ducking (`sidechaincompress` or volume envelopes).
- **Canvas vs. One-Shot Audio**: Prefer `tts` / `music` / `audio_generation` nodes inside reusable canvases when building workflows; reserve `generate_speech` and `generate_music` for quick standalone one-off audio tests.
