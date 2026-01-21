# momentum_detector.py

import cv2
import numpy as np


def update_momentum_profile(profile, image_path):
    """
    Detects momentum characteristics from chart image
    and updates the Chart_Profile dictionary.
    """

    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError("Chart image not found")

    img = cv2.resize(img, (900, 500))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)

    contours, _ = cv2.findContours(
        edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    candle_heights = []
    candle_centers_x = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)

        # Noise filtering
        if h < 40 or w > 20:
            continue

        candle_heights.append(h)
        candle_centers_x.append(x + w // 2)

    if len(candle_heights) < 5:
        profile["momentum"]["strength"] = "weak"
        profile["momentum"]["consistency"] = "low"
        return profile

    # ─────────────────────────────
    # 1. Candle size statistics
    # ─────────────────────────────
    avg_height = np.mean(candle_heights)
    max_height = np.max(candle_heights)

    # Impulse vs pullback heuristic
    if max_height > avg_height * 1.6:
        impulse_strength = "high"
    elif max_height > avg_height * 1.2:
        impulse_strength = "medium"
    else:
        impulse_strength = "low"

    # Pullback strength (small candles after big ones)
    small_candles = [h for h in candle_heights if h < avg_height * 0.8]
    pullback_ratio = len(small_candles) / len(candle_heights)

    if pullback_ratio > 0.5:
        pullback_strength = "weak"
    elif pullback_ratio > 0.3:
        pullback_strength = "medium"
    else:
        pullback_strength = "strong"

    # ─────────────────────────────
    # 2. Momentum consistency
    # ─────────────────────────────
    variance = np.var(candle_heights)

    if variance < avg_height * 5:
        consistency = "high"
    elif variance < avg_height * 12:
        consistency = "medium"
    else:
        consistency = "low"

    # ─────────────────────────────
    # 3. Direction inference (from structure)
    # ─────────────────────────────
    direction = profile.get("direction", "neutral")

    # ─────────────────────────────
    # 4. Update Chart_Profile
    # ─────────────────────────────
    profile["momentum"]["direction"] = direction
    profile["momentum"]["strength"] = impulse_strength
    profile["momentum"]["consistency"] = consistency
    profile["momentum"]["impulse_strength"] = impulse_strength
    profile["momentum"]["pullback_strength"] = pullback_strength

    return profile
