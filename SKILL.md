---
name: ugc-video-prompt-optimizer
description: Optimize a user-provided script and product references into a Seedance 2.5-ready UGC video prompt with product-truth locking, user-supplied multi-state reference chains, hand-ownership logic, camera-visibility and cut-continuity preflight, continuous timestamped beats, configurable transitions, and a copy-ready output compiler capped at 1500 Unicode characters. Use when the user supplies a script plus product material and wants a realistic short-form product video prompt, especially for pressing, opening, pulling, dispensing, unboxing, reveal, or other hand-driven product actions.
---

# UGC Video Prompt Optimizer

Turn an existing script plus product material into one copy-ready Seedance 2.5 UGC video prompt. Preserve product truth and script meaning while improving spoken rhythm, visible proof, timing, camera behavior, and transitions.

## Required input

Require both:

- A script, voiceover, or spoken-copy draft.
- Product material: reference image, product description, or both.

If either is missing, ask only for the missing input and stop. If a reference image cannot be read, ask the user to upload it again. Do not replace a missing product with a default product.

Treat reference images as the strongest source of visual truth. Treat explicit user product facts as stronger than visual inference. Mark uncertain details as inferred; never present them as observed. Accept optional character views, product views, environment views, physical-state images, and shot-entry anchors from the user. Do not generate, calculate, or pretend to have missing reference views.

For a product action that changes shape, structure, connection, or component visibility, do not treat image count as proof of coverage. Apply the physical-state-chain gate before generating.

## Load references

Always read [`references/seedance-official-distilled.md`](references/seedance-official-distilled.md) before generating a prompt.

Always read [`references/output-compiler-rules.md`](references/output-compiler-rules.md) before final compilation. The 1500-character limit applies only to the final copy-ready Prompt, never to the internal rule library, reference analysis, product lock, state chain, or reality preflight.

Then read:

- [`references/ugc-formats.md`](references/ugc-formats.md) to select the primary UGC format and allocate beats.
- [`references/transition-rules.md`](references/transition-rules.md) whenever transitions are enabled, requested, or implied by multiple scenes or camera setups.
- [`references/physical-interaction-rules.md`](references/physical-interaction-rules.md) whenever the script includes pressing, squeezing, opening, detaching, pulling, dispensing, wearing, nested components, or coordinated hand actions.
- [`references/reality-preflight-rules.md`](references/reality-preflight-rules.md) before final delivery, and earlier whenever the script contains readable text, hidden information, multiple actors, reverse angles, camera moves, or cuts.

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
output:
  max_unicode_characters: 1500
  target_fill: preserve-detail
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

For `complex` actions, continue to the state-chain gate below. Do not use a fixed image-count threshold.

### 2. Build the reference pack and physical-state chain

Classify only user-provided material and assign stable IDs:

- `identity`: character or product appearance views.
- `physical-state`: start, key intermediate, and completed product states.
- `spatial`: environment layout, actor positions, and screen direction.
- `shot-anchor`: the intended composition or arrival state after a cut.
- `motion`: a video showing the complete operation path.

Bind references explicitly in the internal plan and final prompt, such as `@人物图1`, `@产品状态图3`, `@环境图2`, and `@切镜图1`. Do not ask for generic three-view sets when they do not solve the planned shot.

For every complex action, write the required state chain first:

```text
S0 start -> S1 contact/unlock -> S2 key intermediate -> S3 completed -> S4 recovery, when applicable
```

Record for each state: connected components, fixed components, moving component and path, hand contact, product orientation, visible surface, and who can see any revealed information. Map every required state to one or more supplied reference IDs. A clear motion reference may cover intermediate states only when the connection point, path, and completion are visible.

Apply conditional gating:

- Missing optional identity, spatial, or shot-anchor views: continue with a named consistency risk.
- Missing a noncritical intermediate state: continue only if the motion reference resolves it; otherwise ask for that state.
- Missing the connection point, key deformation, nested reveal, or completed state of the core product action: ask only for the missing state image or operation video and stop.
- Never replace a missing mechanical state with stronger prose, an invented view, or a hidden cut.

### 3. Map hand ownership

Before timing the script, define:

- Every person whose hands may enter frame.
- The support hand and its fixed contact point.
- The action hand, grip point, direction, and path.
- Any permitted handoff and its exact boundary.
- The final state of both hands and the product.

Default to one actor performing the full product operation. After a giver or camera operator hands over the product, their hands must stay out of frame unless the script explicitly requires another interaction. Keep wrist or forearm ownership visible during critical actions. Never allow an anonymous third hand, mid-action hand swap, reversed direction, or changing grip point.

### 4. Diagnose the script

Extract:

- Core message and strongest hook.
- Product claims and the visible proof required for each claim.
- Spoken lines that are repetitive, written rather than spoken, or too long for the target duration.
- Natural reaction points and product-action points.
- Required closing message.

Preserve facts and stance. Reorder, shorten, or naturalize phrasing only when it improves delivery. Never change the product promise to make the video easier to generate.

### 5. Route the UGC format

Select one primary format and at most one supporting format from `ugc-formats.md`. If the user names a format, obey it unless it conflicts with the script or product; state the conflict briefly instead of silently changing direction.

### 6. Set duration and beats

Use a user-specified duration. Otherwise choose 10, 15, or 30 seconds from the amount of essential spoken and visual material and state the assumption.

Build beats around changes in attention, evidence, action, or reaction. Do not force every video into fixed `0-2 / 2-5 / 5-8 / 8-10` blocks.

Every beat must contain:

- Continuous start and end times.
- Stage name and communication purpose.
- Concrete visible action.
- Phone camera behavior and framing.
- Product proof or reaction evidence.
- Bound reference IDs for this beat.
- Camera-side visibility: what the lens can see, what each actor can see, and which information remains hidden.
- Product state at the end of the beat.
- Hand owner, support hand, action hand, and grip state.
- Continuity-in and continuity-out states for product, hands, actors, camera side, and screen direction.
- Spoken line and sound, when present.
- End state.
- Transition to the next beat, when used.

### 7. Build the global UGC lock

Write one global block before the timeline. Include only facts that must remain stable:

```text
拍摄现实 + 人物 + 场景与光线 + 商品锁定 + 手部角色
+ 镜头与声音 + 表演核心 + 禁止项
```

Keep the global block concise. Do not copy long cinematic face, costume, or era descriptions unless the user specifically needs character continuity.

### 8. Compile transitions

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

Treat pressing, opening, detaching, pulling, and dispensing as continuous proof actions. Do not place occlusion, loss of focus, or a hidden cut over an unfinished proof action. Transition only before the action or after the completed state has been clearly held. Prefer a restrained `natural-cut` when a camera move adds no information. Move the camera only when the new viewpoint is itself part of the storytelling.

### 9. Run reality preflight and validate

Audit the compiled prompt, not only the source script. Check five independent layers:

1. Physical state: components, connections, deformation, paths, and end states remain possible.
2. Hand logic: ownership, reachability, grip, left/right role, and handoff boundaries remain possible.
3. Camera geometry: the lens can only show surfaces facing or exposed to it; actor knowledge and audience knowledge remain distinct.
4. Cut continuity: the next shot starts from a compatible product, hand, actor, camera-side, and screen-direction state.
5. Reveal and emotion: information becomes visible before the reaction it causes; no premature tears, surprise, or spoken conclusion.

Use `pass`, `risk`, or `fail` internally. Fix every `fail`. Report each remaining `risk` with the missing optional reference that would reduce it.

Check before delivery:

- Timeline starts at `0.0s`, ends at the exact target duration, and has no gaps or overlaps.
- Spoken lines can plausibly fit their blocks.
- Every product claim has visible proof or is removed from the optimized script.
- Every required physical state is covered by a user-supplied reference, or visibly resolved by a motion reference.
- Components remain conserved through every product state; nothing appears, disappears, or changes identity.
- Every visible hand has one declared owner; support and action hands keep their role, grip point, and direction.
- Every hand action is reachable from the actor's body position and camera framing.
- Every readable surface is oriented toward the lens at the moment it becomes readable; otherwise change the camera or use a direct cut.
- Every cut preserves or deliberately re-establishes product state, hand state, actor position, camera side, and screen direction.
- Every emotional reaction follows the information that causes it.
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
  "reference_pack": {
    "items": [
      {"id": "product-state-1", "type": "physical-state", "subject": "product", "state": "closed"}
    ],
    "optional_missing": ["receiver side identity view"],
    "conflicts": []
  },
  "physical_reference": {
    "complexity": "complex",
    "has_motion_reference": false,
    "required_states": ["closed", "half-open", "fully-open"],
    "covered_states": ["closed", "half-open", "fully-open"],
    "state_chain": ["closed", "half-open", "fully-open"],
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
  "reality_preflight": {
    "physical_state": "pass",
    "hand_logic": "pass",
    "camera_geometry": "pass",
    "cut_continuity": "pass",
    "reveal_order": "pass",
    "unresolved": []
  },
  "beats": [{
    "start": 0.0,
    "end": 3.0,
    "purpose": "hook",
    "action": "...",
    "camera": "...",
    "evidence": "...",
    "reference_ids": ["product-state-1"],
    "visibility": "lens sees the product front; hidden note remains unreadable",
    "product_state": "...",
    "hand_state": "...",
    "continuity_in": "...",
    "continuity_out": "...",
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

### 10. Compile the final Prompt

After the complete internal plan passes reality preflight and structural validation, compile it with `references/output-compiler-rules.md`.

- Keep the complete plan as the source of truth; never shorten the rule library or preflight inputs to meet the output limit.
- Count only the copy-ready Prompt code block. Exclude `识别与配置`, `优化后的口播脚本`, headings, character-count labels, risk notes, and next-step text.
- Keep each final Prompt at or below 1500 Unicode characters, including whitespace, line breaks, and punctuation.
- For complex multi-state actions, aim for roughly 1100-1500 characters when the information warrants it. Do not pad, but do not keep shortening once the Prompt is complete and under the limit.
- Preserve protected constraints before removing decorative or repeated wording. If protected constraints alone cannot fit, reduce video scope or report the conflict; never silently delete physical, hand, camera, continuity, reveal-order, exact-text, or timing controls.
- When local execution is available, save only the Prompt body to UTF-8 text and run `python scripts/check_prompt_length.py <prompt.txt> --target-min 1100` for complex videos. Fix every over-limit result before delivery.

## Output contract

Return exactly three sections unless the user asks for another format.

### 识别与配置

State briefly:

- Selected duration.
- Primary and supporting UGC format.
- Product truth lock.
- Physical-state-chain coverage, bound reference IDs, optional missing anchors, and conflicts.
- Hand owner, support hand, action hand, and any permitted handoff.
- Reality-preflight result for physical state, hand logic, camera geometry, cut continuity, and reveal order.
- Transition mode, preset, density, and chosen transition types.
- Any important assumption or unresolved product risk.

### 优化后的口播脚本

Return the final spoken copy so the user can verify that meaning and claims were preserved. Do not include production directions in this section.

### 最终视频 Prompt

The copy-ready code block in this section must be at most 1500 Unicode characters. Label the heading `最终视频 Prompt（N/1500字符）` with the measured count; the label is outside the count.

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

【参考图绑定】
@人物图1：身份与外观锚点，仅约束对应人物。
@产品状态图1：产品起始状态；@产品状态图2：关键中间状态；@产品状态图3：完成状态。
@环境图1 / @切镜图1：仅在对应场景或镜头中调用。

【时间戳剧本分镜】
[00.0-XX.Xs] 【阶段名】——镜头目的
动作 / 物理指令：...
手机镜头：...
参考图调用：...
镜头 / 人物可见信息：...
商品证据 / 人物反应：...
段尾商品状态 / 手部状态：...
连续性入点 / 出点：...
台词 / 声音：...
段尾状态 / 转场指令：...

[XX.X-XX.Xs] 【下一阶段】——镜头目的
...

【全局连续性要求】
人物、商品、手部、光线、镜头侧、运动方向、声音、空间关系和信息揭示顺序保持一致。
```

## Stop conditions

Stop and ask one concise question when:

- The script is absent.
- Product material is absent or unreadable.
- A core product action lacks its connection point, required key intermediate state, or completed state, and no clear motion reference resolves the gap.
- Supplied references conflict on product structure or state and the conflict changes the planned action.
- The user requests a manual transition but does not identify the transition type or boundary.
- A required product claim cannot be supported by the supplied product facts.

Otherwise make reasonable production assumptions, state them briefly, and complete the prompt.
