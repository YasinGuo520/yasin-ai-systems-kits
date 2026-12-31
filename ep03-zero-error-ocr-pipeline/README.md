# ep03-zero-error-ocr-pipeline

Companion open-source kit for **Yasin AI Systems EP03**: *PDF Invoice OCR with Python & Vision LLMs — 0% Error Pipeline*.

## 📺 Architecture Walkthrough (3.5 Min)
One red company stamp over a single decimal point silently turned `$1,280.00` into `$12,800` inside a valid JSON payload—here is the 3-layer deterministic fix (OpenCV deskew + HSV stamp removal + coordinate-locked `Decimal` math gate):

👉 **[Watch the Full Pipeline Breakdown on YouTube](https://youtu.be/vQM9_0SgQ30)**

## What's Inside
- `ocr_preprocess.py` — Layer 1 optical preprocessing (auto-deskew, HSV red-stamp stripping, CLAHE + unsharp ink sharpening).
- `bbox_validator.py` — Layer 2 & 3 coordinate-locked bounding-box checker + deterministic Python `Decimal` arithmetic gate (`$0.00` tolerance).
- `run_eval.py` — Generates 20 synthetic stress-test invoices (clean, skewed, red stamps, coffee stains, 10× decimal typos, 1¢ rounding drift, missing `[x, y]` boxes) and runs end-to-end verification.

## Quick Start
```bash
pip install opencv-python numpy
python3 run_eval.py
```

Expected output:
```text
EVAL COMPLETE: 20/20 passed | silent_errors=0 | report=eval_report.json
```

## Production Rule #01
> **Vision LLM ≠ OCR Engine.**  
> Never let probability sign off on an invoice without pixel coordinates and deterministic math.
