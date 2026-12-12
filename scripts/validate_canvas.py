#!/usr/bin/env python3
"""Validator for AI Implementation Blueprint (6S Canvas JSON + BPMN 2.0 XML).

Runs 5 Deployment Readiness (DR) checks, 9 Cross-Layer Consistency (CC) checks,
and structural BPMN 2.0 XML checks on AS-IS and TO-BE diagrams.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BPMN_NS = {"bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL"}


def _non_empty(val) -> bool:
    if isinstance(val, str):
        return bool(val.strip())
    if isinstance(val, (list, dict)):
        return len(val) > 0
    return val is not None


def inspect_bpmn(path: Path) -> dict:
    """Parse a BPMN 2.0 XML file and return structural counts and errors."""
    result = {"exists": path.exists(), "valid_xml": False, "errors": [], "counts": {}}
    if not path.exists():
        result["errors"].append(f"Missing BPMN file: {path}")
        return result

    try:
        tree = ET.parse(path)
        root = tree.getroot()
        result["valid_xml"] = True
    except ET.ParseError as exc:
        result["errors"].append(f"Invalid XML in {path.name}: {exc}")
        return result

    tags = [
        "participant",
        "process",
        "lane",
        "startEvent",
        "endEvent",
        "userTask",
        "serviceTask",
        "exclusiveGateway",
        "boundaryEvent",
        "sequenceFlow",
        "messageFlow",
    ]
    counts = {tag: len(root.findall(f".//bpmn:{tag}", BPMN_NS)) for tag in tags}
    result["counts"] = counts

    if counts["process"] == 0:
        result["errors"].append(f"{path.name}: no <bpmn:process> element found.")
    if counts["startEvent"] == 0:
        result["errors"].append(f"{path.name}: no <bpmn:startEvent> found.")
    if counts["endEvent"] == 0:
        result["errors"].append(f"{path.name}: no <bpmn:endEvent> found.")
    if counts["lane"] == 0:
        result["errors"].append(f"{path.name}: no <bpmn:lane> found (roles/systems must be separated).")

    return result


def run_dr_checks(canvas: dict) -> list[tuple[str, bool, str]]:
    """Run 5 Deployment Readiness (DR) checks."""
    meta = canvas.get("metadata", {})
    layers = canvas.get("layers_6s", {})
    s1 = layers.get("S1_source", {})
    s2 = layers.get("S2_success", {})
    s3 = layers.get("S3_safety", {})
    s5 = layers.get("S5_switch", {})
    s6 = layers.get("S6_sharpen", {})

    return [
        (
            "DR-1 Foundation & Intent",
            _non_empty(s1.get("S11_intent")) and _non_empty(s2.get("S21_outcome")),
            "S11_intent and S21_outcome must be non-empty.",
        ),
        (
            "DR-2 Named Accountability",
            _non_empty(meta.get("named_owner")) and _non_empty(s3.get("S31_named_owner")),
            "Both metadata.named_owner and S31_named_owner must be specified.",
        ),
        (
            "DR-3 Safety & Access Scope",
            _non_empty(s3.get("S32_constraints")) and _non_empty(s3.get("S38_access_scope")),
            "S32_constraints and S38_access_scope (least privilege) must be defined.",
        ),
        (
            "DR-4 Exception & Manual Fallback",
            _non_empty(s5.get("S51_exception_table")) and _non_empty(s5.get("S54_manual_fallback")),
            "S51_exception_table and S54_manual_fallback must be defined.",
        ),
        (
            "DR-5 Drift & Outcome Monitoring",
            _non_empty(s6.get("S65_drift_monitor")) and _non_empty(s6.get("S68_business_indicator")),
            "S65_drift_monitor and S68_business_indicator must be defined.",
        ),
    ]


def run_cc_checks(canvas: dict, as_is: dict | None, to_be: dict | None) -> list[tuple[str, bool, str]]:
    """Run 9 Cross-Layer Consistency (CC) checks."""
    disc = canvas.get("discovery", {})
    layers = canvas.get("layers_6s", {})
    s1 = layers.get("S1_source", {})
    s2 = layers.get("S2_success", {})
    s3 = layers.get("S3_safety", {})
    s4 = layers.get("S4_steering", {})
    s5 = layers.get("S5_switch", {})
    s6 = layers.get("S6_sharpen", {})

    risk = disc.get("eu_ai_act_risk", "minimal")
    autonomy = s4.get("autonomy_level", "")
    to_be_counts = to_be.get("counts", {}) if to_be else {}

    return [
        (
            "CC-1 Human Atrophy vs Human Layer Index",
            _non_empty(s1.get("S14_atrophy_risks")) and _non_empty(s6.get("S66_human_layer_index")),
            "S14_atrophy_risks must pair with S66_human_layer_index monitoring.",
        ),
        (
            "CC-2 Business Target vs Outcome Indicator",
            _non_empty(s2.get("S25_business_target")) and _non_empty(s6.get("S68_business_indicator")),
            "S25_business_target must be tracked by S68_business_indicator.",
        ),
        (
            "CC-3 Quality Bar vs Automated Validation",
            _non_empty(s2.get("S24_quality_bar")) and _non_empty(s6.get("S62_automated_validation")),
            "S24_quality_bar examples must map to S62_automated_validation.",
        ),
        (
            "CC-4 Safety Gates vs Decision Rights",
            _non_empty(s3.get("S36_tech_vs_human_gate")) and _non_empty(s4.get("S41_decision_rights")),
            "S36_tech_vs_human_gate must align with S41_decision_rights.",
        ),
        (
            "CC-5 High-Risk EU AI Act vs Autonomy",
            not (risk == "high" and autonomy == "full_autonomy_with_monitoring"),
            "High-risk EU AI Act systems cannot use full_autonomy_with_monitoring without HITL.",
        ),
        (
            "CC-6 Default State & Secondary Escalation",
            s5.get("S52_default_state") in {"PAUSE", "CONTINUE WITH FLAG", "PARTIAL DELIVERY"}
            and _non_empty(s5.get("S53_secondary_escalation")),
            "S52_default_state must be valid and paired with S53_secondary_escalation.",
        ),
        (
            "CC-7 Input Contract vs Dependencies",
            _non_empty(s3.get("S39_input_contract")) and _non_empty(s4.get("S42_dependencies")),
            "S39_input_contract must align with S42_dependencies (upstream/downstream).",
        ),
        (
            "CC-8 BPMN AS-IS & TO-BE Structural Integrity",
            (as_is is None or (as_is["valid_xml"] and not as_is["errors"]))
            and (to_be is None or (to_be["valid_xml"] and not to_be["errors"])),
            "Provided AS-IS and TO-BE BPMN files must be valid XML with process, lanes, startEvent, and endEvent.",
        ),
        (
            "CC-9 TO-BE BPMN HITL Alignment",
            to_be is None
            or autonomy == "full_autonomy_with_monitoring"
            or (to_be_counts.get("userTask", 0) > 0),
            "TO-BE BPMN must include at least one <bpmn:userTask> for HITL unless full autonomy is selected.",
        ),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate 6S Canvas JSON and BPMN 2.0 XML files.")
    parser.add_argument("--canvas", required=True, type=Path, help="Path to 04_canvas_state.json")
    parser.add_argument("--as-is", type=Path, default=None, help="Path to 02_process_as_is.bpmn")
    parser.add_argument("--to-be", type=Path, default=None, help="Path to 03_process_to_be.bpmn")
    args = parser.parse_args()

    if not args.canvas.exists():
        print(f"[ERROR] Canvas JSON not found: {args.canvas}", file=sys.stderr)
        return 1

    canvas = json.loads(args.canvas.read_text(encoding="utf-8"))
    as_is = inspect_bpmn(args.as_is) if args.as_is else None
    to_be = inspect_bpmn(args.to_be) if args.to_be else None

    dr_results = run_dr_checks(canvas)
    cc_results = run_cc_checks(canvas, as_is, to_be)

    all_passed = True
    print("=== DEPLOYMENT READINESS (DR: 5 checks) ===")
    for name, ok, msg in dr_results:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_passed = False
        print(f"[{status}] {name}" + ("" if ok else f" -> {msg}"))

    print("\n=== CROSS-LAYER CONSISTENCY (CC: 9 checks) ===")
    for name, ok, msg in cc_results:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_passed = False
        print(f"[{status}] {name}" + ("" if ok else f" -> {msg}"))

    for label, bpmn_res in [("AS-IS", as_is), ("TO-BE", to_be)]:
        if bpmn_res and bpmn_res["errors"]:
            all_passed = False
            print(f"\n[BPMN {label} ERRORS]")
            for err in bpmn_res["errors"]:
                print(f"  - {err}")

    print(f"\nOVERALL: {'PASS (14/14)' if all_passed else 'FAIL'}")
    return 0 if all_passed else 2


if __name__ == "__main__":
    sys.exit(main())
