---
name: ugc-video-prompt-optimizer
description: Optimize a user-provided script and product references into a Seedance 2.5-ready UGC video prompt with product-truth locking, physical-reference coverage, hand-ownership logic, continuous timestamped beats, and configurable transitions. Use when the user supplies a script plus product material and wants a realistic short-form product video prompt, especially for pressing, opening, pulling, dispensing, unboxing, or other hand-driven product actions.
---

# UGC Video Prompt Optimizer

Turn an existing script plus product material into one copy-ready Seedance 2.5 UGC video prompt. Preserve product truth and script meaning while improving spoken rhythm, visible proof, timing, camera behavior, and transitions.

## Required input

Require both:

- A script, voiceover, or spoken-copy draft.
- Product material: reference image, product description, or both.

If either is missing, ask only for the missing input and stop. If a reference image cannot be read, ask the user to upload it again. Do not replace a missing product with a default product.

Treat reference images as the strongest source of visual truth. Treat explicit user product facts as stronger than visual inference. Mark uncertain details as inferred; never present them as observed.

For a product action that changes shape, structure, connection, or component visibility, do not treat one appearance image plus one result image as sufficient. Apply the physical-reference gate in the workflow before generating.

## Load references

Always read [`references/seedance-official-distilled.md`](references/seedance-official-distilled.md) before generating a prompt.

Then read:

- [`references/ugc-formats.md`](references/ugc-formats.md) to select the primary UGC format and allocate beats.
- [`references/transition-rules.md`](references/transition-rules.md) whenever transitions are enabled, requested, or implied by multiple scenes or camera setups.
- [`references/physical-interaction-rules.md`](references/physical-interaction-rules.md) whenever the script includes pressing, squeezing, opening, detaching, pulling, dispensing, wearing, nested components, or coordinated hand actions.

## Defaults

Use these only when the user does not override them:

```yaml
model: Seedance 2.5
platform: TikTok
aspect_ratio: 9:16
ugc_type: auto
transition:
  mode: auto
  instruction_depth: precise
  preset: natural
  density: low
```

Match the spoken language to the source script. For U.S. TikTok, write prompt directions in Chinese and spoken lines in natural American English. Default to commerce-first visible proof, not ASMR, unless the script or user explicitly asks for ASMR.

## Workflow

### 1. Lock product truth

Create an internal product lock before rewriting:

- Product category and overall shape.
- Color, material, surface, transparency, and structure.
- Logo, printed text, packaging, and fixed marks.
- How the product is held, opened, applied, pressed, worn, or used.
- Visible behavior that proves the claim.
- Details that must not change.
- Unclear details and compliance risks.

Do not invent performance, ingredients, specifications, medical effects, brand claims, packaging text, or before/after results.

Classify physical complexity:

- `simple`: holding, rotating, or static display without structural or deformation change.
- `complex`: pressing, deforming, opening, detaching, pulling, dispensing, nested reveals, or coordinated two-hand operation.

For `complex` actions, build a reference-coverage map before continuing. Require either at least four images of the same product covering start, intermediate, and end states, or one short motion reference plus a clear appearance image. For pressing or squeezing, require before-contact, maximum deformation, and released recovery. For opening or pulling, require the connection point and at least one intermediate state.

If the core physical action is not supported, ask only for the missing state images or a short operation video and stop. Do not fill the mechanical gap with stronger wording.

### 2. Map hand ownership

Before timing the script, define:

- Every person whose hands may enter frame.
- The support hand and its fixed contact point.
- The action hand, grip point, direction, and path.
- Any permitted handoff and its exact boundary.
- The final state of both hands and the product.

Default to one actor performing the full product operation. After a giver or camera operator hands over the product, their hands must stay out of frame unless the script explicitly requires another interaction. Keep wrist or forearm ownership visible during critical actions. Never allow an anonymous third hand, mid-action hand swap, reversed direction, or changing grip point.

### 3. Diagnose the script

Extract:

- Core message and strongest hook.
- Product claims and the visible proof required for each claim.
- Spoken lines that are repetitive, written rather than spoken, or too long for the target duration.
- Natural reaction points and product-action points.
- Required closing message.

Preserve facts and stance. Reorder, shorten, or naturalize phrasing only when it improves delivery. Never change the product promise to make the video easier to generate.

### 4. Route the UGC format

Select one primary format and at most one supporting format from `ugc-formats.md`. If the user names a format, obey it unless it conflicts with the script or product; state the conflict briefly instead of silently changing direction.

### 5. Set duration and beats

Use a user-specified duration. Otherwise choose 10, 15, or 30 seconds from the amount of essential spoken and visual material and state the assumption.

Build beats around changes in attention, evidence, action, or reaction. Do not force every video into fixed `0-2 / 2-5 / 5-8 / 8-10` blocks.

Every beat must contain:

- Continuous start and end times.
- Stage name and communication purpose.
- Concrete visible action.
- Phone camera behavior and framing.
- Product proof or reaction evidence.
- Product state at the end of the beat.
- Hand owner, support hand, action hand, and grip state.
- Spoken line and sound, when present.
- End state.
- Transition to the next beat, when used.

### 6. Build the global UGC lock

Write one global block before the timeline. Include only facts that must remain stable:

```text
拍摄现实 + 人物 + 场景与光线 + 商品锁定 + 手部角色
+ 镜头与声音 + 表演核心 + 禁止项
```

Keep the global block concise. Do not copy long cinematic face, costume, or era descriptions unless the user specifically needs character continuity.

### 7. Compile transitions

Treat transitions as configuration, not decorative wording.

- `off`: keep one-take continuity or restrained direct cuts; do not invent transition effects.
- `auto`: choose the most motivated UGC transition from the adjacent actions.
- `manual`: use the user-specified type and boundary.

Default `auto` output must still be precise. Compile every chosen transition as:

```text
previous end state
-> physical trigger
-> visible bridge or full occlusion
-> next arrival state
-> continuity constraints
```

Place the transition inside the end of the current timestamp block. It consumes time inside the total duration; never append extra transition time outside the timeline.

Treat pressing, opening, detaching, pulling, and dispensing as continuous proof actions. Do not place occlusion, loss of focus, or a hidden cut over an unfinished proof action. Transition only before the action or after the completed state has been clearly held.

### 8. Validate

Check before delivery:

- Timeline starts at `0.0s`, ends at the exact target duration, and has no gaps or overlaps.
- Spoken lines can plausibly fit their blocks.
- Every product claim has visible proof or is removed from the optimized script.
- Every complex physical action has start, intermediate, and end reference coverage, or a motion reference.
- Components remain conserved through every product state; nothing appears, disappears, or changes identity.
- Every visible hand has one declared owner; support and action hands keep their role, grip point, and direction.
- Product identity, state, logo, hands, lighting, and motion direction remain continuous.
- Every transition has a physical cause and a defined arrival state.
- Occlusion transitions explicitly cover the full frame.
- Transition density fits the duration and does not turn UGC into a showreel.
- No placeholders remain in the final prompt.

When local execution is available, serialize the internal plan to JSON and run:

```text
python scripts/validate_prompt.py <plan.json>
```

Use this compact internal schema; it is not part of the default user-facing output:

```json
{
  "duration": 15,
  "ugc_type": "product-demo",
  "optimized_script": "...",
  "physical_reference": {
    "complexity": "complex",
    "image_count": 4,
    "has_motion_reference": false,
    "stages": ["start", "mid-action", "end"],
    "unresolved": []
  },
  "product_lock": {"do_not_change": ["shape", "color", "logo"]},
  "hand_logic": {
    "mode": "single-actor",
    "owners": ["creator"],
    "support_hand": "left hand supports the product base",
    "action_hand": "right hand operates from one fixed grip point",
    "do_not_change": ["owner", "left/right roles", "grip point", "motion direction"]
  },
  "global": {
    "capture": "...",
    "environment": "...",
    "creator": "...",
    "product": "...",
    "performance_core": "...",
    "prohibited": ["..."]
  },
  "transition_config": {
    "mode": "auto",
    "instruction_depth": "precise",
    "preset": "natural",
    "density": "low"
  },
  "beats": [{
    "start": 0.0,
    "end": 3.0,
    "purpose": "hook",
    "action": "...",
    "camera": "...",
    "evidence": "...",
    "product_state": "...",
    "hand_state": "...",
    "transition_to_next": {
      "type": "product-occlusion",
      "window_start": 2.5,
      "window_end": 3.0,
      "trigger": "...",
      "bridge": "产品完整覆盖画面",
      "arrival": "...",
      "preserve": ["product", "hand", "motion direction"]
    }
  }]
}
```

Fix every reported error before delivery.

## Output contract

Return exactly three sections unless the user asks for another format.

### 识别与配置

State briefly:

- Selected duration.
- Primary and supporting UGC format.
- Product truth lock.
- Physical-reference coverage and any missing operation state.
- Hand owner, support hand, action hand, and any permitted handoff.
- Transition mode, preset, density, and chosen transition types.
- Any important assumption or unresolved product risk.

### 优化后的口播脚本

Return the final spoken copy so the user can verify that meaning and claims were preserved. Do not include production directions in this section.

### 最终视频 Prompt

Use this structure, replacing every bracketed field with concrete content:

```text
【视频规格】
模型、时长、画幅、平台、UGC类型。

【全局 UGC 设定】
拍摄现实：...
人物：...
场景与光线：...
商品锁定：...
手部角色：...
镜头与声音：...
表演核心：...
禁止项：...

【时间戳剧本分镜】
[00.0-XX.Xs] 【阶段名】——镜头目的
动作 / 物理指令：...
手机镜头：...
商品证据 / 人物反应：...
段尾商品状态 / 手部状态：...
台词 / 声音：...
段尾状态 / 转场指令：...

[XX.X-XX.Xs] 【下一阶段】——镜头目的
...

【全局连续性要求】
人物、商品、手部、光线、运动方向、声音和空间关系保持一致。
```

## Stop conditions

Stop and ask one concise question when:

- The script is absent.
- Product material is absent or unreadable.
- A complex product action lacks start, intermediate, or end-state references and no motion reference is supplied.
- The user requests a manual transition but does not identify the transition type or boundary.
- A required product claim cannot be supported by the supplied product facts.

Otherwise make reasonable production assumptions, state them briefly, and complete the prompt.
