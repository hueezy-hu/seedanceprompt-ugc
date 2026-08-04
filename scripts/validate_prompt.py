#!/usr/bin/env python3
"""Validate an internal UGC prompt plan before compiling the final prompt.

Usage: python validate_prompt.py plan.json
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any


UGC_TYPES = {
    "selfie-review", "product-demo", "problem-solution", "unboxing",
    "comparison", "lifestyle-routine",
}
TRANSITION_MODES = {"off", "auto", "manual"}
INSTRUCTION_DEPTHS = {"broad", "precise"}
TRANSITION_PRESETS = {"natural", "dynamic", "continuous"}
TRANSITION_DENSITIES = {"low", "medium", "high"}
TRANSITION_TYPES = {
    "product-occlusion", "hand-occlusion", "action-match", "camera-turn",
    "foreground-pass", "focus-shift", "similar-object", "sound-bridge",
    "natural-cut", "model-choice",
}
PHYSICAL_COMPLEXITIES = {"simple", "complex"}
HAND_MODES = {"none", "single-actor", "handoff", "multi-actor"}
REFERENCE_TYPES = {"identity", "physical-state", "spatial", "shot-anchor", "motion"}
PREFLIGHT_RESULTS = {"pass", "risk", "not-applicable"}
EPSILON = 1e-6


def _is_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _non_empty_string_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and bool(value)
        and all(_non_empty_string(item) for item in value)
    )


def _string_list(value: Any) -> bool:
    return isinstance(value, list) and all(_non_empty_string(item) for item in value)


def _non_negative_int(value: Any) -> bool:
    return type(value) is int and value >= 0


def validate_plan(plan: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(plan, dict):
        return ["E_ROOT: plan must be a JSON object"]

    duration = plan.get("duration")
    if not _is_number(duration) or duration <= 0:
        errors.append("E_DURATION: duration must be a positive finite number")

    if plan.get("ugc_type") not in UGC_TYPES:
        errors.append(f"E_UGC_TYPE: ugc_type must be one of {sorted(UGC_TYPES)}")
    if not _non_empty_string(plan.get("optimized_script")):
        errors.append("E_SCRIPT: optimized_script must be a non-empty string")

    reference_pack = plan.get("reference_pack")
    reference_ids: set[str] = set()
    physical_state_refs: set[str] = set()
    motion_reference_ids: set[str] = set()
    optional_missing: Any = None
    if not isinstance(reference_pack, dict):
        errors.append("E_REFERENCE_PACK: reference_pack must be an object")
    else:
        items = reference_pack.get("items")
        optional_missing = reference_pack.get("optional_missing")
        conflicts = reference_pack.get("conflicts")
        if not isinstance(items, list) or not items:
            errors.append("E_REFERENCE_PACK: reference_pack.items must be a non-empty list")
        else:
            for index, item in enumerate(items):
                label = f"reference_pack.items[{index}]"
                if not isinstance(item, dict):
                    errors.append(f"E_REFERENCE_ITEM: {label} must be an object")
                    continue
                for key in ("id", "type", "subject", "state"):
                    if not _non_empty_string(item.get(key)):
                        errors.append(f"E_REFERENCE_ITEM: {label}.{key} must be a non-empty string")
                reference_id = item.get("id")
                reference_type = item.get("type")
                if _non_empty_string(reference_id):
                    if reference_id in reference_ids:
                        errors.append(f"E_REFERENCE_ID: duplicate reference id {reference_id!r}")
                    reference_ids.add(reference_id)
                if reference_type not in REFERENCE_TYPES:
                    errors.append(
                        f"E_REFERENCE_TYPE: {label}.type must be one of {sorted(REFERENCE_TYPES)}"
                    )
                if reference_type == "physical-state" and _non_empty_string(item.get("state")):
                    physical_state_refs.add(item["state"])
                if reference_type == "motion" and _non_empty_string(reference_id):
                    motion_reference_ids.add(reference_id)
        if not _string_list(optional_missing):
            errors.append("E_REFERENCE_PACK: optional_missing must be a list of non-empty strings")
        if not _string_list(conflicts):
            errors.append("E_REFERENCE_PACK: conflicts must be a list of non-empty strings")
        elif conflicts:
            errors.append("E_REFERENCE_CONFLICT: resolve structural reference conflicts before generation")

    physical_reference = plan.get("physical_reference")
    physical_complexity: Any = None
    if not isinstance(physical_reference, dict):
        errors.append("E_PHYSICAL_REFERENCE: physical_reference must be an object")
    else:
        physical_complexity = physical_reference.get("complexity")
        has_motion_reference = physical_reference.get("has_motion_reference")
        required_states = physical_reference.get("required_states")
        covered_states = physical_reference.get("covered_states")
        state_chain = physical_reference.get("state_chain")
        unresolved = physical_reference.get("unresolved")

        if physical_complexity not in PHYSICAL_COMPLEXITIES:
            errors.append(
                f"E_PHYSICAL_REFERENCE: complexity must be one of {sorted(PHYSICAL_COMPLEXITIES)}"
            )
        if type(has_motion_reference) is not bool:
            errors.append("E_PHYSICAL_REFERENCE: has_motion_reference must be a boolean")
        if not _non_empty_string_list(required_states):
            errors.append("E_PHYSICAL_REFERENCE: required_states must be a non-empty list")
        if not _non_empty_string_list(covered_states):
            errors.append("E_PHYSICAL_REFERENCE: covered_states must be a non-empty list")
        if not _non_empty_string_list(state_chain):
            errors.append("E_PHYSICAL_REFERENCE: state_chain must be a non-empty list")
        if not _string_list(unresolved):
            errors.append("E_PHYSICAL_REFERENCE: unresolved must be a list of non-empty strings")

        if physical_complexity == "complex":
            if isinstance(required_states, list) and len(set(required_states)) < 3:
                errors.append(
                    "E_PHYSICAL_COVERAGE: complex actions require at least three distinct physical states"
                )
            if isinstance(required_states, list) and isinstance(covered_states, list):
                missing_states = sorted(set(required_states) - set(covered_states))
                if missing_states:
                    errors.append(
                        "E_PHYSICAL_COVERAGE: missing required states: " + ", ".join(missing_states)
                    )
            if isinstance(required_states, list) and isinstance(state_chain, list):
                omitted_states = sorted(set(required_states) - set(state_chain))
                if omitted_states:
                    errors.append(
                        "E_STATE_CHAIN: state_chain omits required states: " + ", ".join(omitted_states)
                    )
                if len(state_chain) != len(set(state_chain)):
                    errors.append("E_STATE_CHAIN: state_chain must not repeat states")
            if type(has_motion_reference) is bool:
                if has_motion_reference and not motion_reference_ids:
                    errors.append(
                        "E_MOTION_REFERENCE: has_motion_reference requires a bound motion item"
                    )
                if not has_motion_reference and isinstance(covered_states, list):
                    unbound_states = sorted(set(covered_states) - physical_state_refs)
                    if unbound_states:
                        errors.append(
                            "E_PHYSICAL_BINDING: covered states lack physical-state references: "
                            + ", ".join(unbound_states)
                        )
            if isinstance(unresolved, list) and unresolved:
                errors.append(
                    "E_PHYSICAL_UNRESOLVED: resolve complex-action reference gaps before prompt generation"
                )

    product_lock = plan.get("product_lock")
    if not isinstance(product_lock, dict) or not product_lock:
        errors.append("E_PRODUCT_LOCK: product_lock must be a non-empty object")
    elif not _non_empty_string_list(product_lock.get("do_not_change")):
        errors.append("E_PRODUCT_LOCK: product_lock.do_not_change must be a non-empty list")

    hand_logic = plan.get("hand_logic")
    hand_mode: Any = None
    if not isinstance(hand_logic, dict):
        errors.append("E_HAND_LOGIC: hand_logic must be an object")
    else:
        hand_mode = hand_logic.get("mode")
        if hand_mode not in HAND_MODES:
            errors.append(f"E_HAND_LOGIC: mode must be one of {sorted(HAND_MODES)}")
        if hand_mode != "none":
            if not _non_empty_string_list(hand_logic.get("owners")):
                errors.append("E_HAND_LOGIC: visible hands require declared owners")
            for key in ("support_hand", "action_hand"):
                if not _non_empty_string(hand_logic.get(key)):
                    errors.append(f"E_HAND_LOGIC: hand_logic.{key} must be a non-empty string")
            if not _non_empty_string_list(hand_logic.get("do_not_change")):
                errors.append("E_HAND_LOGIC: visible hands require do_not_change rules")

    global_lock = plan.get("global")
    required_global = {
        "capture", "environment", "creator", "product", "performance_core", "prohibited"
    }
    if not isinstance(global_lock, dict):
        errors.append("E_GLOBAL: global must be an object")
    else:
        missing = sorted(required_global - set(global_lock))
        if missing:
            errors.append(f"E_GLOBAL: missing global fields: {', '.join(missing)}")
        for key in required_global - {"prohibited"}:
            if key in global_lock and not _non_empty_string(global_lock[key]):
                errors.append(f"E_GLOBAL: global.{key} must be a non-empty string")
        if "prohibited" in global_lock and not _non_empty_string_list(global_lock["prohibited"]):
            errors.append("E_GLOBAL: global.prohibited must be a non-empty list")

    transition_config = plan.get("transition_config")
    mode: Any = None
    instruction_depth: Any = None
    if not isinstance(transition_config, dict):
        errors.append("E_TRANSITION_CONFIG: transition_config must be an object")
    else:
        mode = transition_config.get("mode")
        instruction_depth = transition_config.get("instruction_depth")
        if mode not in TRANSITION_MODES:
            errors.append(f"E_TRANSITION_CONFIG: mode must be one of {sorted(TRANSITION_MODES)}")
        if instruction_depth not in INSTRUCTION_DEPTHS:
            errors.append(
                f"E_TRANSITION_CONFIG: instruction_depth must be one of {sorted(INSTRUCTION_DEPTHS)}"
            )
        if transition_config.get("preset") not in TRANSITION_PRESETS:
            errors.append(
                f"E_TRANSITION_CONFIG: preset must be one of {sorted(TRANSITION_PRESETS)}"
            )
        if transition_config.get("density") not in TRANSITION_DENSITIES:
            errors.append(
                f"E_TRANSITION_CONFIG: density must be one of {sorted(TRANSITION_DENSITIES)}"
            )

    reality_preflight = plan.get("reality_preflight")
    required_preflight = {
        "physical_state", "hand_logic", "camera_geometry", "cut_continuity",
        "reveal_order", "unresolved",
    }
    if not isinstance(reality_preflight, dict):
        errors.append("E_PREFLIGHT: reality_preflight must be an object")
    else:
        missing = sorted(required_preflight - set(reality_preflight))
        if missing:
            errors.append(f"E_PREFLIGHT: missing fields: {', '.join(missing)}")
        for key in required_preflight - {"unresolved"}:
            if key in reality_preflight and reality_preflight[key] not in PREFLIGHT_RESULTS:
                errors.append(
                    f"E_PREFLIGHT: {key} must be one of {sorted(PREFLIGHT_RESULTS)}"
                )
        unresolved_preflight = reality_preflight.get("unresolved")
        if not _string_list(unresolved_preflight):
            errors.append("E_PREFLIGHT: unresolved must be a list of non-empty strings")
        elif unresolved_preflight:
            errors.append("E_PREFLIGHT_UNRESOLVED: fix all failed reality checks before generation")
        if (
            any(reality_preflight.get(key) == "risk" for key in required_preflight - {"unresolved"})
            and isinstance(optional_missing, list)
            and not optional_missing
        ):
            errors.append("E_PREFLIGHT_RISK: risk status requires a named optional missing reference")

    beats = plan.get("beats")
    if not isinstance(beats, list) or not beats:
        errors.append("E_BEATS: beats must be a non-empty list")
        return errors

    previous_end: float | int | None = None
    transition_count = 0
    required_beat_fields = {
        "start", "end", "purpose", "action", "camera", "evidence",
        "reference_ids", "visibility", "product_state", "hand_state",
        "continuity_in", "continuity_out",
    }

    for index, beat in enumerate(beats):
        label = f"beats[{index}]"
        if not isinstance(beat, dict):
            errors.append(f"E_BEAT_TYPE: {label} must be an object")
            continue

        missing = sorted(required_beat_fields - set(beat))
        if missing:
            errors.append(f"E_BEAT_REQUIRED: {label} missing fields: {', '.join(missing)}")

        start = beat.get("start")
        end = beat.get("end")
        if not _is_number(start) or not _is_number(end):
            errors.append(f"E_BEAT_TIME: {label} start and end must be finite numbers")
        elif end <= start:
            errors.append(f"E_BEAT_TIME: {label} end must be greater than start")
        else:
            if index == 0 and abs(start) > EPSILON:
                errors.append("E_TIMELINE_START: first beat must start at 0.0")
            if previous_end is not None:
                delta = start - previous_end
                if delta > EPSILON:
                    errors.append(f"E_GAP: gap before {label}: {delta:.3f}s")
                elif delta < -EPSILON:
                    errors.append(f"E_OVERLAP: overlap before {label}: {-delta:.3f}s")
            previous_end = end

        for key in (
            "purpose", "action", "camera", "evidence", "visibility",
            "product_state", "hand_state", "continuity_in", "continuity_out",
        ):
            if key in beat and not _non_empty_string(beat[key]):
                errors.append(f"E_BEAT_CONTENT: {label}.{key} must be a non-empty string")

        beat_reference_ids = beat.get("reference_ids")
        if not _string_list(beat_reference_ids):
            errors.append(f"E_BEAT_REFERENCE: {label}.reference_ids must be a list of reference IDs")
        elif any(reference_id not in reference_ids for reference_id in beat_reference_ids):
            unknown = sorted(
                reference_id for reference_id in beat_reference_ids if reference_id not in reference_ids
            )
            errors.append(
                f"E_BEAT_REFERENCE: {label} uses unknown reference IDs: {', '.join(unknown)}"
            )

        transition = beat.get("transition_to_next")
        is_last = index == len(beats) - 1
        if is_last and transition not in (None, {}):
            errors.append("E_LAST_TRANSITION: last beat must not transition to another beat")
            continue
        if transition in (None, {}):
            continue

        transition_count += 1
        if mode == "off":
            errors.append(f"E_TRANSITION_OFF: {label} has a transition while mode is off")
        if not isinstance(transition, dict):
            errors.append(f"E_TRANSITION_TYPE: {label}.transition_to_next must be an object or null")
            continue

        transition_type = transition.get("type")
        if transition_type not in TRANSITION_TYPES:
            errors.append(
                f"E_TRANSITION_TYPE: {label} transition type must be one of {sorted(TRANSITION_TYPES)}"
            )
        if transition_type == "model-choice":
            if instruction_depth != "broad":
                errors.append(
                    f"E_TRANSITION_CHOICE: {label} model-choice requires broad instruction depth"
                )
            allowed_types = transition.get("allowed_types")
            if not _non_empty_string_list(allowed_types):
                errors.append(
                    f"E_TRANSITION_CHOICE: {label} model-choice requires allowed_types"
                )
            elif any(item not in TRANSITION_TYPES - {"model-choice"} for item in allowed_types):
                errors.append(
                    f"E_TRANSITION_CHOICE: {label} allowed_types contains an unsupported type"
                )

        window_start = transition.get("window_start")
        window_end = transition.get("window_end")
        if not _is_number(window_start) or not _is_number(window_end):
            errors.append(f"E_TRANSITION_TIME: {label} transition window must use finite numbers")
        elif _is_number(start) and _is_number(end):
            if window_start < start - EPSILON or window_end > end + EPSILON or window_end <= window_start:
                errors.append(f"E_TRANSITION_TIME: {label} transition window must sit inside the beat")
            if abs(window_end - end) > EPSILON:
                errors.append(f"E_TRANSITION_END: {label} transition must end at the beat boundary")

        if instruction_depth == "precise":
            for key in ("trigger", "bridge", "arrival"):
                if not _non_empty_string(transition.get(key)):
                    errors.append(f"E_TRANSITION_DETAIL: {label} transition.{key} is required")
            preserve = transition.get("preserve")
            if not _non_empty_string_list(preserve):
                errors.append(f"E_TRANSITION_DETAIL: {label} transition.preserve must be a non-empty list")

        if transition_type in {"product-occlusion", "hand-occlusion", "foreground-pass"}:
            bridge = transition.get("bridge", "")
            if not isinstance(bridge, str) or not any(
                marker in bridge.lower()
                for marker in ("fully", "full frame", "完整", "完全遮挡", "占满画面")
            ):
                errors.append(
                    f"E_OCCLUSION_COVERAGE: {label} occlusion bridge must explicitly cover the full frame"
                )

    if _is_number(duration) and _is_number(previous_end) and abs(previous_end - duration) > EPSILON:
        errors.append(
            f"E_TIMELINE_END: final beat ends at {previous_end:.3f}s, expected {duration:.3f}s"
        )
    if mode in {"auto", "manual"} and len(beats) > 1 and transition_count == 0:
        errors.append("E_TRANSITION_MISSING: enabled multi-beat plans need at least one transition")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python validate_prompt.py <plan.json>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    try:
        plan = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"E_INPUT: {exc}", file=sys.stderr)
        return 2

    errors = validate_plan(plan)
    if errors:
        for error in errors:
            print(error)
        return 1
    print("Prompt plan is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
