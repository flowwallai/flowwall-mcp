# Living Workflows with Canvas `llm` Nodes

Use these patterns when a workflow must adapt to **changing inputs** (new product photos, fresh reference videos, swapped topics) or **swapped downstream models** inside FlowWall itself or after publishing as a reusable template.

Prefer assigning ONE stage-focused `controls.llmSkill` per `llm` node (from `get_node_kind_details("llm")`'s 5-stage catalog: `story_script` -> `storyboard` -> `directing` -> `analysis` -> `prompt_compile`) instead of writing long generic meta-prompts into bare `llm` nodes.

---

## Pattern 1: Stage-Decomposed Production Pipeline (Recommended for Reusable Drama / Ads / MV / Explainers)

Separate **human-editable creative planning** (model-agnostic) from **downstream model prompt compilation** (model-aware):

```text
[creative-brief (text)] ──> [storyboard-director (llm, llmSkill="CommercialAdStoryboard", llmChat="on")]
[product-img (asset)]   ──┬────────────────────────┘
                          │
                          ├──> [asset-extractor (llm, llmSkill="ScriptAssetExtraction", llmAutoTextNodes="on")]
                          │       └──(export)──> [keyframe-briefs (derived text)] ──> [keyframe (image)]
                          │
                          └──> [video-compiler (llm, llmSkill="VideoPromptCompile", llmAutoTextNodes="on")]
                                  └──(export)──> [shot-1-prompt .. shot-N-prompt (derived text)] ──> [shot-1 .. shot-N (video)]
```

- **Why this works better than one overloaded LLM node**:
  - `storyboard-director` outputs a clean, human-reviewable storyboard with **0.1s dynamic pacing** (no mechanical equal-length cuts) that stays completely model-agnostic; the creator can iterate in chat mode (`llmChat="on"`) without fighting video model syntax.
  - **Stage-first slot sizing (for dense multi-shot stories)**: When producing a dense multi-shot story (for example, a 30s 14–18 shot drama), run `storyboard-director` FIRST, read its natural scene/generation groups via `read_node_output`, and THEN wire `video-compiler` derived slots + downstream video generators aligned to those real scene boundaries (**3–6 cuts / 5–12s per unit**, keeping <= 8 cuts per 15s clip) rather than blindly slicing mid-shot at 15.0s.
  - `video-compiler` (`llmSkill="VideoPromptCompile"`) strips human storyboard commentary and post-edit-only cues, folds internal sub-second choreography cues into compact prose, binds wired `@names`, and **automatically inspects the wired downstream video generators (1–2 hops)** at runtime to inject the exact target model & mode rules. Swapping a downstream video model only requires rerunning `video-compiler` (`ImagePromptCompile` and `AudioPromptCompile` work the same way for image and audio branches).
  - Keep each `llm` node's `prompt` brief and task-specific (e.g., target total duration, aspect ratio, language, must-keep facts or reserved subtitle/logo zones) — do not repeat generic craft rules already carried by `controls.llmSkill`.
  - **Model tiering & wave pacing**: For multi-stage storyboard/compiler pipelines, pick fast, reliable high-instruction LLM tiers from `get_node_kind_details("llm")` (reserving slow deep-reasoning models for isolated single-node planning), and keep parallel `run_nodes` LLM waves modest (<= 3–4 concurrent LLM nodes per wave on the same canvas).

---

## Pattern 2: Single-Stage Multimodal Analyzer -> 1-to-1 Prompt Compiler (Fast Single-Shot)

Best for single-shot product showcases, quick image edits, or turning an already finalized script directly into one generation prompt:

```text
[product-img (asset_url)] ──┬──(referenceImages)──> [shot-compiler (llm, llmSkill="VideoPromptCompile", llmAutoTextNodes="off")] ──(output->prompt)──> [hero-shot (video)]
[brief-or-script (text)]  ──┴──(prompt)───────────┘                                                                                                        ▲
                                                                                                                                      [product-img] ───────┘ (image)
```

### Task Brief for `shot-compiler` (`llm` node with `llmSkill="VideoPromptCompile"`)
Keep the user's variable input in `brief-or-script`, and put only scoped unit constraints in `shot-compiler.prompt`:

```text
Compile the connected product image and brief into ONE continuous 6.0-second video prompt for the connected hero-shot node. Keep bottom 15% clean for later subtitles; match the language of the brief.
```

---

## Pattern 3 (Recommended for 2–10 Shots / Deliverables): Multi-Slot `llm` -> Derived `text` Nodes -> Parallel Generators

Best for multi-shot ads, viral video remakes (`get_recipe("remake_from_reference_video")`), or asset sheets where **one** `llm` node outputs **2–10** separate, human-editable `text` nodes wired to separate downstream generators:

```text
[ref-video / product-img] ──(referenceVideos/Images)──> [breakdown-or-compiler (llm, llmSkill="VideoShotBreakdown" | "VideoPromptCompile", llmAutoTextNodes="on")]
[brand-brief (text)]      ──(prompt)──────────────────┘   │ (export)
                                                          ├──> [shot-1-prompt (derived text)] ──(prompt)──> [shot-1 (video)]
                                                          ├──> [shot-2-prompt (derived text)] ──(prompt)──> [shot-2 (video)]
                                                          └──> [voiceover-copy (derived text)] ─(prompt)──> [narration (tts)]
```

### Wiring in One `add_nodes` Call (`0 credits`)
- Option A (pre-named fixed slots — cleanest for templates): include `kind="text"` nodes with descriptive titles (`shot-1-prompt`, `shot-2-prompt`, `voiceover-copy`) and wire `edges=[{source:"#0", source_handle:"export", target:"#1"}, ...]`, then wire each text node's `output` to its downstream generator's `prompt`.
- Option B (auto-inserted slots): wire `{source:"#0", source_handle:"export", target:"#video1", target_handle:"prompt"}` directly — the server automatically inserts a named derived `text` node in between, enables `llmAutoTextNodes="on"`, and returns it in `inserted_nodes`.
- Option C (0-slot auto-creation): create the `llm` node with `controls={"llmAutoTextNodes": "on", "llmSkill": "..."}` and no pre-wired export slots; on first run the model creates 0–10 derived `text` nodes automatically, which then lock in as fixed slots on subsequent reruns. On multi-row or dense canvases, prefer Option A (pre-wired named slots) when deliverables are known upfront, or call `arrange_canvas` right after Option C completes so newly auto-created cards stay neatly aligned beside their source `llm`.
- **Why this beats direct `llm.output` fan-out**: Commentary and creative notes stay inside `llm.outputText`, each derived `text` node holds ONLY its own pure deliverable, custom titles and downstream links persist on rerun, and `disconnect_nodes` / `delete_nodes` cleanly detaches any slot back into a plain `text` node without losing text.

---

## Pattern 4: Hierarchical Shot Compilers (When Exceeding 10 Slots or Mixing Different Specialist Stages)

If a large project needs **more than 10** independent prompt outputs or distinct specialist skills per branch, layer `Stage 1 Upstream Planner LLM -> Stage 2 N Per-Shot Compiler LLMs -> N Generators`:

```text
[ref-video (asset_url)] ──(referenceVideos)──> [director-breakdown (llm, llmSkill="VideoShotBreakdown")]
[user-product (asset)]  ──────────────────────────────┼──> [compiler-shot-1 (llm, llmSkill="VideoPromptCompile", llmAutoTextNodes="off")] ──> [shot-1 (video)]
[brand-brief (text)]    ──────────────────────────────┴──> [compiler-shot-2 (llm, llmSkill="VideoPromptCompile", llmAutoTextNodes="off")] ──> [shot-2 (video)]
```

In each `compiler-shot-N.prompt`, state only the slice boundary (e.g., *"Extract ONLY Shot 1 from the connected breakdown, swap the hero product to @user-product, and compile a pure video prompt."*).

---

## Pattern 5: Mandatory Output Inspection Gate

Before triggering downstream image or video generation after an `llm` step finishes:
1. Check `derived_text_nodes` returned by `get_run_status`, `get_canvas`, `inspect_nodes`, or `read_node_output(flow_id, llm_node_id)`.
2. Call `read_node_output(flow_id, node_id)` (follow `next_offset` until `complete == true`) on the `llm` node **and each derived `text` node** feeding downstream generation.
3. Verify five quality gates:
   - **Zero wrapper / delimiter clutter**: No `"Here is your prompt:"`, `"```"`, `"Shot 1:"`, or stray markup tags inside any text feeding a generator;
   - **Exact `@name` bindings**: Every `@name` token matches `prompt_bindings` on the downstream target node;
   - **Clean static asset sheets**: Derived turnaround / empty-room prompts from `ScriptAssetExtraction` describe ONLY the clean static reference sheet (no leaked future-shot states like stains, lightning variants, or broken props);
   - **Compact executable prompt density**: Compiled video prompts keep shot-level `0.1s` timecodes (without 20–30 nested sub-second choreography micro-timestamps or post-edit black-frame cues) and fit comfortable model budgets (~300–650 chars for 5–10s clips, ~750–1,200 chars for 15s multi-shot clips); compiled image prompts translate motion jargon into static still-frame composition;
   - **Zero reference contradiction**: Do not re-describe or contradict visual details already locked by a wired reference image.
4. If a derived text slot needs a quick wording tweak, edit it directly via `update_nodes` (`0 credits`) or turn on `llmChat="on"` and run the `llm` node with a targeted follow-up (manual edits to derived text nodes are automatically synced to the LLM on the next chat turn).
