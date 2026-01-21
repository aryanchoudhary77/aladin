# choch_bos_detector.py

import cv2
import numpy as np


def update_choch_bos_profile(profile, image_path):
    """
    Detects BOS (Break of Structure) and
    CHOCH (Change of Character) from swing behavior.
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

    swing_highs = []
    swing_lows = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if h < 40 or w > 20:
            continue
        swing_highs.append(y)
        swing_lows.append(y + h)

    if len(swing_highs) < 4 or len(swing_lows) < 4:
        profile["structure"]["violation"] = False
        profile["warnings"] = {"choch": False, "bos": False}
        return profile

    # Sort (old → new)
    swing_highs = sorted(swing_highs)
    swing_lows = sorted(swing_lows)

    prev_high, last_high = swing_highs[-2], swing_highs[-1]
    prev_low, last_low = swing_lows[-2], swing_lows[-1]

    direction = profile.get("direction")

    bos = False
    choch = False

    # ─────────────────────────────
    # BOS / CHOCH LOGIC
    # ─────────────────────────────
    if direction == "bullish":
        if last_high < prev_high:
            bos = True
        if last_low > prev_low:
            choch = True

    elif direction == "bearish":
        if last_low > prev_low:
            bos = True
        if last_high < prev_high:
            choch = True

    # ─────────────────────────────
    # Update profile
    # ─────────────────────────────
    profile.setdefault("warnings", {})
    profile["warnings"]["bos"] = bos
    profile["warnings"]["choch"] = choch

    if choch:
        profile["structure"]["violation"] = True

    return profile
