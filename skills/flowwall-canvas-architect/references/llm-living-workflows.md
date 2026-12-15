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

## Pattern 2: Reference Video Breakdown -> Hierarchical Shot Compilers

Best for "remake this viral ad/style with my product" workflows (`get_recipe("remake_from_reference_video")`).

```text
[ref-video (asset_url)] ──(referenceVideos)──> [director-breakdown (llm, video-capable)]
[user-product (asset_url)] ───────────────────────────┼──> [compiler-shot-1 (llm)] ──(prompt)──> [shot-1 (video)]
[brand-brief (text)]       ───────────────────────────┴──> [compiler-shot-2 (llm)] ──(prompt)──> [shot-2 (video)]
```

### Why Two LLM Layers Are Required
- `director-breakdown` watches `@ref-video` (MUST pick an `llm` model whose `inputs` include `referenceVideos`) and outputs a structured multi-shot plan (pacing, shot scale, camera moves, transitions, and voiceover beat).
- You NEVER wire `director-breakdown` directly into multiple `video.prompt` handles — every video node would receive the whole multi-shot document!
- Instead, each downstream `compiler-shot-N` (`llm`) receives `director-breakdown` + `user-product` + `brand-brief` and compiles **strictly Shot N's pure prompt** in 1-to-1 pairing with `shot-N`.

### Meta-Prompt Template for `compiler-shot-N`
```text
Read the multi-shot breakdown and extract ONLY Shot 1. Rewrite it for our connected @user-product and @style-anchor.

Hard rules:
- Output ONLY the pure generation prompt for Shot 1 (no "Shot 1:" header, no explanations).
- Keep the original shot's camera energy and timing rhythm, while swapping the subject to @user-product.
- Bind wired visual references literally using @user-product and @style-anchor; describe only motion, camera, and lighting changes.
- Output in the same language as the creative brief.
```

---

## Pattern 3: Mandatory Output Inspection Gate

Before triggering downstream image or video generation after an `llm` step finishes:
1. Call `read_node_output(flow_id, llm_node_id)` (follow `next_offset` until `complete == true`).
2. Verify three things:
   - No wrapper clutter (`"Here is your prompt:"`, `"```"`, `"Shot 1:"`),
   - Exact `@name` tokens match `prompt_bindings` on the downstream target node,
   - Zero contradictory visual descriptions fighting the wired reference image.
3. If an `llm` prompt compiler misbehaves, refine the `llm` node's instruction once via `update_nodes` and re-run only that `llm` node (`scope="current"`), saving video generation credits.
