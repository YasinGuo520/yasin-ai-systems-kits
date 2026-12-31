#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zero-Error PDF & OCR Pipeline — Layer 2 & 3:
Coordinate-Locked Bounding-Box Validator + Deterministic Decimal Arithmetic Gate
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any


@dataclass(frozen=True)
class FieldBox:
    value: str
    bbox: tuple[int, int, int, int]  # (x1, y1, x2, y2)


def _to_decimal(raw: str) -> Decimal:
    cleaned = raw.strip().replace("$", "").replace(",", "")
    try:
        return Decimal(cleaned).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Unparseable numeric field: {raw!r}") from exc


def _validate_bbox(name: str, bbox: Any) -> tuple[int, int, int, int]:
    if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
        raise ValueError(f"{name}: missing or invalid [x1, y1, x2, y2] bounding box")
    x1, y1, x2, y2 = (int(v) for v in bbox)
    if x1 < 0 or y1 < 0 or x2 <= x1 or y2 <= y1:
        raise ValueError(f"{name}: degenerate bounding box {bbox}")
    return (x1, y1, x2, y2)


def validate_invoice_record(record: dict[str, Any], tolerance: Decimal = Decimal("0.00")) -> dict[str, Any]:
    """
    Validate extracted invoice line item:
    1) Every financial field must carry a valid [x1, y1, x2, y2] pixel box.
    2) unit_price * qty == subtotal within strict Decimal tolerance ($0.00 default).
    """
    inv_id = str(record.get("invoice_id", "UNKNOWN"))
    required = ("unit_price", "qty", "subtotal")
    boxes: dict[str, tuple[int, int, int, int]] = {}
    parsed: dict[str, Decimal] = {}

    for key in required:
        node = record.get(key)
        if not isinstance(node, dict) or "value" not in node:
            return {
                "invoice_id": inv_id,
                "status": "HARD_BLOCK",
                "reason": f"MISSING_FIELD_OR_COORDS:{key}",
                "route": "slack_human_review",
                "payout_allowed": False,
            }
        try:
            boxes[key] = _validate_bbox(key, node.get("bbox"))
            parsed[key] = _to_decimal(str(node["value"]))
        except ValueError as err:
            return {
                "invoice_id": inv_id,
                "status": "HARD_BLOCK",
                "reason": str(err),
                "route": "slack_human_review",
                "payout_allowed": False,
            }

    expected = (parsed["unit_price"] * parsed["qty"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    delta = abs(expected - parsed["subtotal"])

    if delta > tolerance:
        return {
            "invoice_id": inv_id,
            "status": "HARD_BLOCK",
            "reason": "ARITHMETIC_MISMATCH",
            "ocr_unit_price": f"{parsed['unit_price']:.2f}",
            "ocr_qty": f"{parsed['qty']:.0f}",
            "expected_subtotal": f"{expected:.2f}",
            "printed_subtotal": f"{parsed['subtotal']:.2f}",
            "delta": f"{delta:.2f}",
            "evidence_bboxes": boxes,
            "route": "slack_human_review",
            "payout_allowed": False,
        }

    return {
        "invoice_id": inv_id,
        "status": "VERIFIED_PASS",
        "reason": "EXACT_MATCH",
        "unit_price": f"{parsed['unit_price']:.2f}",
        "qty": f"{parsed['qty']:.0f}",
        "subtotal": f"{parsed['subtotal']:.2f}",
        "delta": "0.00",
        "evidence_bboxes": boxes,
        "route": "auto_post_ledger",
        "payout_allowed": True,
    }
