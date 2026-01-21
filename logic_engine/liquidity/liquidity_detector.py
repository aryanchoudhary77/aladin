import cv2
import numpy as np

def update_liquidity_profile(profile, image_path):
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

    highs = []
    lows = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if h < 40 or w > 20:
            continue
        highs.append(y)
        lows.append(y + h)

    if len(highs) < 5:
        profile["liquidity"]["side"] = "unknown"
        profile["liquidity"]["taken"] = False
        profile["liquidity"]["type"] = "none"
        return profile

    highs = sorted(highs)
    lows = sorted(lows)

    range_high = np.mean(highs[:5])
    range_low = np.mean(lows[:5])

    latest_high = highs[-1]
    latest_low = lows[-1]

    if latest_high < range_high:
        profile["liquidity"]["side"] = "buy_side"
        profile["liquidity"]["taken"] = True
        profile["liquidity"]["type"] = "range_high"

    elif latest_low > range_low:
        profile["liquidity"]["side"] = "sell_side"
        profile["liquidity"]["taken"] = True
        profile["liquidity"]["type"] = "range_low"

    else:
        profile["liquidity"]["side"] = "none"
        profile["liquidity"]["taken"] = False
        profile["liquidity"]["type"] = "none"

    return profile
 