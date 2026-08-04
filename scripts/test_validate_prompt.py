#!/usr/bin/env python3
"""Regression checks for validate_prompt.py."""

from __future__ import annotations

from copy import deepcopy

from validate_prompt import validate_plan


def valid_plan() -> dict:
    references = [
        {"id": "p0", "type": "physical-state", "subject": "product", "state": "closed"},
        {"id": "p1", "type": "physical-state", "subject": "product", "state": "half-open"},
        {"id": "p2", "type": "physical-state", "subject": "product", "state": "fully-open"},
    ]
    beat_base = {
        "purpose": "show one verifiable action",
        "action": "the receiver opens the product continuously",
        "camera": "receiver over-shoulder phone shot",
        "evidence": "the shell moves from closed to open without topology changes",
        "reference_ids": ["p0", "p1", "p2"],
        "visibility": "lens sees the opening path; hidden note remains unreadable",
        "product_state": "fully-open",
        "hand_state": "left hand supports; right hand finishes opening",
        "continuity_in": "product closed; receiver owns both visible hands",
        "continuity_out": "product fully open; the same hands keep their grip",
    }
    return {
        "duration": 6,
        "ugc_type": "unboxing",
        "optimized_script": "Wait—what is that?",
        "reference_pack": {"items": references, "optional_missing": [], "conflicts": []},
        "physical_reference": {
            "complexity": "complex",
            "has_motion_reference": False,
            "required_states": ["closed", "half-open", "fully-open"],
            "covered_states": ["closed", "half-open", "fully-open"],
            "state_chain": ["closed", "half-open", "fully-open"],
            "unresolved": [],
        },
        "product_lock": {"do_not_change": ["shape", "component count", "opening direction"]},
        "hand_logic": {
            "mode": "single-actor",
            "owners": ["receiver"],
            "support_hand": "receiver left hand supports the base",
            "action_hand": "receiver right hand opens from the fixed seam",
            "do_not_change": ["owner", "left/right roles", "grip point"],
        },
        "global": {
            "capture": "handheld phone UGC",
            "environment": "living room",
            "creator": "same receiver throughout",
            "product": "same plush product throughout",
            "performance_core": "suspicion changes only after the reveal",
            "prohibited": ["anonymous hands", "component morphing"],
        },
        "transition_config": {
            "mode": "off", "instruction_depth": "precise",
            "preset": "natural", "density": "low",
        },
        "reality_preflight": {
            "physical_state": "pass",
            "hand_logic": "pass",
            "camera_geometry": "pass",
            "cut_continuity": "not-applicable",
            "reveal_order": "pass",
            "unresolved": [],
        },
        "beats": [{"start": 0.0, "end": 6.0, **beat_base}],
    }


def assert_has(errors: list[str], code: str) -> None:
    assert any(error.startswith(code) for error in errors), (code, errors)


def main() -> None:
    plan = valid_plan()
    assert validate_plan(plan) == [], validate_plan(plan)

    missing_state = deepcopy(plan)
    missing_state["physical_reference"]["covered_states"].remove("half-open")
    assert_has(validate_plan(missing_state), "E_PHYSICAL_COVERAGE")

    unbound_state = deepcopy(plan)
    unbound_state["reference_pack"]["items"] = [
        item for item in unbound_state["reference_pack"]["items"] if item["state"] != "half-open"
    ]
    assert_has(validate_plan(unbound_state), "E_PHYSICAL_BINDING")

    bad_view = deepcopy(plan)
    bad_view["reality_preflight"]["camera_geometry"] = "fail"
    assert_has(validate_plan(bad_view), "E_PREFLIGHT")

    unknown_ref = deepcopy(plan)
    unknown_ref["beats"][0]["reference_ids"] = ["missing"]
    assert_has(validate_plan(unknown_ref), "E_BEAT_REFERENCE")

    risk_without_anchor = deepcopy(plan)
    risk_without_anchor["reality_preflight"]["camera_geometry"] = "risk"
    assert_has(validate_plan(risk_without_anchor), "E_PREFLIGHT_RISK")

    print("All validator regression checks passed.")


if __name__ == "__main__":
    main()
