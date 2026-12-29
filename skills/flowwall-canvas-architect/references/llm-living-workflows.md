# Living Workflows with Canvas `llm` Nodes

Use these patterns when a workflow must adapt to **changing inputs** (new product photos, fresh reference videos, swapped topics) inside FlowWall itself or after publishing as a reusable template.

---

## Pattern 1: Multimodal Input Analyzer -> 1-to-1 Shot Prompt Compiler

Best for single-shot or product-showcase pipelines where replacing one uploaded image must rewrite the downstream video prompt automatically.

```text
[product-img (asset_url)] ──┬──(referenceImages)──> [shot-brain (llm)] ──(prompt)──> [hero-shot (video)]
[brief-input (text)]      ──┴──(prompt)───────────┘                                        ▲
                                                                       [product-img] ──────┘ (image)
```

### Meta-Prompt Template for `shot-brain` (`llm` node)
Store this in `shot-brain.prompt` (keep user's variable creative direction in `brief-input`):

```text
Analyze the connected product image and the user's brief. Write ONE continuous 6-second video generation prompt for the connected video node.

Hard output rules:
1. Output ONLY the final video prompt text — no greeting, no headings, no quotes, no commentary, no markdown.
2. Start by binding the connected visual asset exactly as @product-img (do NOT invent another handle).
3. Do NOT re-describe @product-img's static color, logo, or shape already visible in the image.
4. Focus strictly on subject motion, hand/camera movement, lighting shift, and subtle sound atmosphere.
5. Keep it concise (2-4 crisp sentences), matching the language of the brief.
```

---

## Pattern 2 (Recommended for 2–10 Shots / Deliverables): Single Multi-Slot `llm` Brain -> Derived `text` Nodes -> Parallel Generators

Best for multi-shot ads, viral video remakes (`get_recipe("remake_from_reference_video")`), or multi-variant scripts where **one** `llm` node analyzes upstream media/briefs and outputs **2–10** separate, human-editable `text` nodes wired to separate downstream generators.

```text
[ref-video / product-img] ──(referenceVideos/Images)──> [director-brain (llm, llmAutoTextNodes="on")]
[brand-brief (text)]      ──(prompt)──────────────────┘   │ (export)
                                                          ├──> [shot-1-prompt (derived text)] ──(prompt)──> [shot-1 (video)]
                                                          ├──> [shot-2-prompt (derived text)] ──(prompt)──> [shot-2 (video)]
                                                          └──> [voiceover-copy (derived text)] ─(prompt)──> [narration (tts)]
```

### Wiring in One `add_nodes` Call (`0 credits`)
- Option A (pre-named fixed slots — cleanest for templates): include `kind="text"` nodes with descriptive titles (`shot-1-prompt`, `shot-2-prompt`, `voiceover-copy`) and wire `edges=[{source:"#0", source_handle:"export", target:"#1"}, ...]`, then wire each text node's `output` to its downstream generator's `prompt`.
- Option B (auto-inserted slots): wire `{source:"#0", source_handle:"export", target:"#video1", target_handle:"prompt"}` directly — the server automatically inserts a named derived `text` node in between, enables `llmAutoTextNodes="on"`, and returns it in `inserted_nodes`.
- Option C (0-slot auto-creation): create the `llm` node with `controls={"llmAutoTextNodes": "on"}` and no pre-wired export slots; on first run the model creates 0–10 derived `text` nodes automatically, which then lock in as fixed slots on subsequent reruns.
- **Why this beats direct `llm.output` fan-out**: Commentary and creative notes stay inside `director-brain.outputText`, each derived `text` node holds ONLY its own pure deliverable, custom titles and downstream links persist on rerun, and `disconnect_nodes` / `delete_nodes` cleanly detaches any slot back into a plain `text` node without losing text.

---

## Pattern 3: Hierarchical Shot Compilers (Only When Exceeding 10 Slots or Needing Separate Specialist Models)

If a large project needs **more than 10** independent prompt outputs or distinct specialist models/skills per branch, layer `1 Upstream Planner LLM -> N Per-Shot LLMs -> N Shot Generators`:

```text
[ref-video (asset_url)] ──(referenceVideos)──> [director-breakdown (llm, video-capable)]
[user-product (asset_url)] ───────────────────────────┼──> [compiler-shot-1 (llm, llmAutoTextNodes="off")] ──(output->prompt)──> [shot-1 (video)]
[brand-brief (text)]       ───────────────────────────┴──> [compiler-shot-2 (llm, llmAutoTextNodes="off")] ──(output->prompt)──> [shot-2 (video)]
```

### Meta-Prompt Template for Direct 1-to-1 `compiler-shot-N` (`llmAutoTextNodes="off"`)
```text
Read the multi-shot breakdown and extract ONLY Shot 1. Rewrite it for our connected @user-product and @style-anchor.

Hard rules:
- Output ONLY the pure generation prompt for Shot 1 (no "Shot 1:" header, no explanations).
- Keep the original shot's camera energy and timing rhythm, while swapping the subject to @user-product.
- Bind wired visual references literally using @user-product and @style-anchor; describe only motion, camera, and lighting changes.
- Output in the same language as the creative brief.
```

---

## Pattern 4: Mandatory Output Inspection Gate

Before triggering downstream image or video generation after an `llm` step finishes:
1. Check `derived_text_nodes` returned by `get_run_status`, `get_canvas`, `inspect_nodes`, or `read_node_output(flow_id, llm_node_id)`.
2. Call `read_node_output(flow_id, node_id)` (follow `next_offset` until `complete == true`) on the `llm` node **and each derived `text` node** feeding downstream generation.
3. Verify three things:
   - No wrapper clutter (`"Here is your prompt:"`, `"```"`, `"Shot 1:"`) inside the text feeding a generator,
   - Exact `@name` tokens match `prompt_bindings` on the downstream target node,
   - Zero contradictory visual descriptions fighting the wired reference image.
4. If a derived text slot needs a quick wording tweak, edit it directly via `update_nodes` (`0 credits`) or turn on `llmChat="on"` and run the `llm` node with a targeted follow-up (manual edits to derived text nodes are automatically synced to the LLM on the next chat turn).
