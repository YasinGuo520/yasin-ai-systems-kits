#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zero-Error PDF & OCR Pipeline — Layer 1: Optical Preprocessing
1. Auto-deskew rotated scans / phone photos back to 0.0 deg
2. Strip red company stamps using HSV dual-band red mask
3. Enhance contrast and sharpen pure black ink edges so decimal dots survive
"""

from __future__ import annotations

import cv2
import numpy as np


def detect_skew_angle(gray: np.ndarray) -> float:
    """Detect dominant text baseline skew angle in degrees (-20..20)."""
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    # Connect characters horizontally into text lines
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 3))
    dilated = cv2.dilate(thresh, kernel, iterations=2)
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    angles = []
    for c in contours:
        if cv2.contourArea(c) < 1200:
            continue
        rect = cv2.minAreaRect(c)
        w, h = rect[1]
        if max(w, h) < 40:
            continue
        angle = rect[2]
        if w < h:
            angle -= 90.0
        # Normalize to [-45, 45]
        while angle > 45.0:
            angle -= 90.0
        while angle < -45.0:
            angle += 90.0
        if abs(angle) <= 20.0:
            angles.append(angle)

    if not angles:
        return 0.0
    return float(np.median(angles))


def rotate_bound_white(img: np.ndarray, angle_deg: float) -> np.ndarray:
    """Rotate image around center without cropping corners, filling white paper."""
    h, w = img.shape[:2]
    center = (w / 2.0, h / 2.0)
    M = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    cos = abs(M[0, 0])
    sin = abs(M[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))
    M[0, 2] += (new_w / 2.0) - center[0]
    M[1, 2] += (new_h / 2.0) - center[1]
    border = (255, 255, 255) if img.ndim == 3 else 255
    return cv2.warpAffine(img, M, (new_w, new_h), flags=cv2.INTER_CUBIC, borderValue=border)


def strip_red_stamp_hsv(bgr: np.ndarray) -> tuple[np.ndarray, float]:
    """
    Strip red company stamp ink using dual HSV hue bands.
    Returns (cleaned_gray, removed_ratio).
    """
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    lower_red1 = np.array([0, 65, 50])
    upper_red1 = np.array([12, 255, 255])
    lower_red2 = np.array([165, 65, 50])
    upper_red2 = np.array([180, 255, 255])
    red_mask = cv2.bitwise_or(
        cv2.inRange(hsv, lower_red1, upper_red1),
        cv2.inRange(hsv, lower_red2, upper_red2),
    )
    removed_ratio = float(np.count_nonzero(red_mask)) / float(red_mask.size)

    # Replace red stamp pixels with neutral light paper background, preserving dark ink underneath
    # Pure red stamps have high R and low G/B; black ink underneath has low R, G, B.
    b, g, r = cv2.split(bgr)
    max_gb = np.maximum(g, b)
    # Use the red channel to keep dark ink under translucent red ink!
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    cleaned = gray.copy()
    is_pure_red = (red_mask > 0) & (r > 130) & (max_gb < 140)
    cleaned[is_pure_red] = r[is_pure_red]
    cleaned[red_mask > 0] = np.clip(cleaned[red_mask > 0].astype(np.int32) + 45, 0, 255).astype(np.uint8)
    return cleaned, removed_ratio


def sharpen_ink(gray: np.ndarray) -> np.ndarray:
    """Gentle CLAHE + unsharp mask so 2px decimal dots snap back into focus."""
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    eq = clahe.apply(gray)
    blur = cv2.GaussianBlur(eq, (0, 0), 1.0)
    sharp = cv2.addWeighted(eq, 1.45, blur, -0.45, 0)
    return sharp


def preprocess_invoice(bgr: np.ndarray) -> dict:
    """Run full Layer-1 optical preprocessing pipeline on a BGR image."""
    gray0 = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    detected_angle = detect_skew_angle(gray0)
    deskewed = rotate_bound_white(bgr, detected_angle) if abs(detected_angle) >= 0.4 else bgr.copy()
    no_red, red_ratio = strip_red_stamp_hsv(deskewed)
    sharpened = sharpen_ink(no_red)
    return {
        "image": sharpened,
        "detected_skew_deg": round(detected_angle, 2),
        "red_stamp_ratio": round(red_ratio, 5),
        "shape": list(sharpened.shape),
    }
