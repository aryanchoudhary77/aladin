# volatility_detector.py

import cv2
import numpy as np


def update_volatility_profile(profile, image_path):
    """
    Detects volatility characteristics from chart image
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

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)

        if h < 40 or w > 20:
            continue

        candle_heights.append(h)

    if len(candle_heights) < 5:
        profile["volatility"]["level"] = "low"
        profile["volatility"]["state"] = "contracting"
        profile["volatility"]["candle_size"] = "small"
        return profile

    avg_height = np.mean(candle_heights)
    recent_avg = np.mean(candle_heights[-5:])
    overall_avg = np.mean(candle_heights)

    # Volatility level
    if avg_height > overall_avg * 1.3:
        level = "high"
    elif avg_height > overall_avg * 0.9:
        level = "normal"
    else:
        level = "low"

    # Expansion vs contraction
    if recent_avg > overall_avg * 1.2:
        state = "expanding"
    elif recent_avg < overall_avg * 0.8:
        state = "contracting"
    else:
        state = "stable"

    # Candle size
    if avg_height > overall_avg * 1.2:
        candle_size = "large"
    elif avg_height < overall_avg * 0.8:
        candle_size = "small"
    else:
        candle_size = "normal"

    profile["volatility"]["level"] = level
    profile["volatility"]["state"] = state
    profile["volatility"]["candle_size"] = candle_size

    return profile
