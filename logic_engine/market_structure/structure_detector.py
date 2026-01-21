# structure_detector.py

import cv2
import numpy as np


def update_structure_profile(profile, image_path):
    """
    Detects market structure (HH-HL / LL-LH / RANGE)
    and updates the given Chart_Profile dictionary.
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

    if len(swing_highs) < 3 or len(swing_lows) < 3:
        profile["structure"]["type"] = "UNKNOWN"
        profile["structure"]["strength"] = "weak"
        profile["structure"]["violation"] = True
        profile["direction"] = "neutral"
        return profile

    swing_highs = sorted(swing_highs)
    swing_lows = sorted(swing_lows)

    last_high, prev_high = swing_highs[-1], swing_highs[-2]
    last_low, prev_low = swing_lows[-1], swing_lows[-2]

    higher_high = last_high < prev_high
    higher_low = last_low < prev_low

    lower_high = last_high > prev_high
    lower_low = last_low > prev_low

    if higher_high and higher_low:
        profile["structure"]["type"] = "HH-HL"
        profile["structure"]["strength"] = "strong"
        profile["structure"]["violation"] = False
        profile["direction"] = "bullish"

    elif lower_high and lower_low:
        profile["structure"]["type"] = "LL-LH"
        profile["structure"]["strength"] = "strong"
        profile["structure"]["violation"] = False
        profile["direction"] = "bearish"

    else:
        profile["structure"]["type"] = "RANGE"
        profile["structure"]["strength"] = "weak"
        profile["structure"]["violation"] = False
        profile["direction"] = "neutral"

    return profile
