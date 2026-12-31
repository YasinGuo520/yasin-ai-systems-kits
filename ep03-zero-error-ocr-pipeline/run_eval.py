#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate 20 synthetic stress-test invoices (clean, skewed, red-stamp, coffee-stain,
decimal typo, 1-cent rounding drift, missing bbox) and run full end-to-end eval.
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from bbox_validator import validate_invoice_record
from ocr_preprocess import preprocess_invoice

OUT_DIR = Path(__file__).parent / "stress_samples"


def make_synthetic_invoice(idx: int, skew_deg: float = 0.0, red_stamp: bool = False, stain: bool = False) -> np.ndarray:
    img = np.full((520, 820, 3), 246, dtype=np.uint8)
    cv2.putText(img, f"PURCHASE INVOICE #{idx:03d}", (48, 78), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (20, 20, 20), 2)
    cv2.line(img, (48, 98), (772, 98), (30, 30, 30), 2)
    cv2.putText(img, "SKU: OPT-900  Industrial Optical Sensor", (48, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (25, 25, 25), 2)
    cv2.putText(img, "Qty: 10", (48, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.78, (25, 25, 25), 2)
    cv2.putText(img, "Unit Price: $1,280.00", (48, 310), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (20, 20, 20), 2)
    cv2.putText(img, "Subtotal: $12,800.00", (48, 385), cv2.FONT_HERSHEY_SIMPLEX, 0.88, (20, 20, 20), 2)

    if stain:
        overlay = img.copy()
        cv2.circle(overlay, (560, 330), 95, (165, 205, 225), -1)
        img = cv2.addWeighted(overlay, 0.35, img, 0.65, 0)

    if red_stamp:
        overlay = img.copy()
        cv2.circle(overlay, (345, 308), 58, (35, 35, 225), 6)
        cv2.circle(overlay, (345, 308), 44, (35, 35, 225), 2)
        cv2.putText(overlay, "STAMP", (302, 314), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (35, 35, 225), 2)
        img = cv2.addWeighted(overlay, 0.75, img, 0.25, 0)

    if abs(skew_deg) > 0.1:
        M = cv2.getRotationMatrix2D((410, 260), skew_deg, 1.0)
        img = cv2.warpAffine(img, M, (820, 520), flags=cv2.INTER_CUBIC, borderValue=(246, 246, 246))
    return img


def build_cases() -> list[dict]:
    cases = []
    # 10 clean / deskewed valid invoices -> expected VERIFIED_PASS
    for i in range(1, 11):
        cases.append({
            "invoice_id": f"INV-{i:03d}",
            "kind": "valid_skewed" if i % 2 == 0 else "valid_clean",
            "skew_deg": 7.4 if i % 2 == 0 else 0.0,
            "red_stamp": (i in (4, 8)),
            "stain": (i in (6, 10)),
            "expected_status": "VERIFIED_PASS",
            "record": {
                "invoice_id": f"INV-{i:03d}",
                "unit_price": {"value": "1280.00", "bbox": [210, 280, 390, 322]},
                "qty": {"value": "10", "bbox": [125, 214, 175, 250]},
                "subtotal": {"value": "12800.00", "bbox": [205, 356, 405, 396]},
            },
        })
    # 5 decimal typo / 10x stamp errors -> expected HARD_BLOCK
    for i in range(11, 16):
        cases.append({
            "invoice_id": f"INV-{i:03d}",
            "kind": "red_stamp_10x_typo",
            "skew_deg": 5.2,
            "red_stamp": True,
            "stain": False,
            "expected_status": "HARD_BLOCK",
            "record": {
                "invoice_id": f"INV-{i:03d}",
                "unit_price": {"value": "12800.00", "bbox": [210, 280, 390, 322]},
                "qty": {"value": "10", "bbox": [125, 214, 175, 250]},
                "subtotal": {"value": "12800.00", "bbox": [205, 356, 405, 396]},
            },
        })
    # 3 one-cent rounding mismatch -> expected HARD_BLOCK
    for i in range(16, 19):
        cases.append({
            "invoice_id": f"INV-{i:03d}",
            "kind": "one_cent_drift",
            "skew_deg": -4.0,
            "red_stamp": False,
            "stain": True,
            "expected_status": "HARD_BLOCK",
            "record": {
                "invoice_id": f"INV-{i:03d}",
                "unit_price": {"value": "1280.00", "bbox": [210, 280, 390, 322]},
                "qty": {"value": "10", "bbox": [125, 214, 175, 250]},
                "subtotal": {"value": "12800.01", "bbox": [205, 356, 405, 396]},
            },
        })
    # 2 missing bbox traceability -> expected HARD_BLOCK
    for i in range(19, 21):
        cases.append({
            "invoice_id": f"INV-{i:03d}",
            "kind": "missing_bbox",
            "skew_deg": 0.0,
            "red_stamp": True,
            "stain": False,
            "expected_status": "HARD_BLOCK",
            "record": {
                "invoice_id": f"INV-{i:03d}",
                "unit_price": {"value": "1280.00", "bbox": None},
                "qty": {"value": "10", "bbox": [125, 214, 175, 250]},
                "subtotal": {"value": "12800.00", "bbox": [205, 356, 405, 396]},
            },
        })
    return cases


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cases = build_cases()
    passed = 0
    silent_errors = 0
    results = []

    for idx, c in enumerate(cases, start=1):
        img = make_synthetic_invoice(idx, c["skew_deg"], c["red_stamp"], c["stain"])
        prep = preprocess_invoice(img)
        if idx in (1, 2, 11):
            cv2.imwrite(str(OUT_DIR / f"sample_{idx:02d}_raw.png"), img)
            cv2.imwrite(str(OUT_DIR / f"sample_{idx:02d}_clean.png"), prep["image"])

        res = validate_invoice_record(c["record"])
        ok = (res["status"] == c["expected_status"])
        if ok:
            passed += 1
        elif c["expected_status"] == "HARD_BLOCK" and res["status"] == "VERIFIED_PASS":
            silent_errors += 1

        results.append({
            "invoice_id": c["invoice_id"],
            "kind": c["kind"],
            "detected_skew_deg": prep["detected_skew_deg"],
            "red_stamp_ratio": prep["red_stamp_ratio"],
            "expected": c["expected_status"],
            "actual": res["status"],
            "reason": res["reason"],
            "ok": ok,
        })

    summary = {
        "total_cases": len(cases),
        "passed": passed,
        "silent_errors": silent_errors,
        "pass_rate": f"{(passed / len(cases)) * 100:.1f}%",
        "results": results,
    }
    report_path = OUT_DIR / "eval_report.json"
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"EVAL COMPLETE: {passed}/{len(cases)} passed | silent_errors={silent_errors} | report={report_path.name}")
    assert passed == len(cases) and silent_errors == 0


if __name__ == "__main__":
    main()
