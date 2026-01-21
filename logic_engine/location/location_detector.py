import cv2
import numpy as np

def update_location_profile(profile, image_path):
    """
    Determines whether price is in premium, equilibrium, or discount
    based on recent range.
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

    highs = []
    lows = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if h < 40 or w > 20:
            continue
        highs.append(y)
        lows.append(y + h)

    if len(highs) < 5:
        profile["location"]["zone"] = "unknown"
        profile["location"]["distance_from_mean"] = "unknown"
        return profile

    highs = sorted(highs)
    lows = sorted(lows)

    range_high = np.mean(highs[:10])
    range_low = np.mean(lows[:10])
    range_mid = (range_high + range_low) / 2

    current_price = (highs[-1] + lows[-1]) / 2

    if current_price > range_mid:
        zone = "premium"
    elif current_price < range_mid:
        zone = "discount"
    else:
        zone = "equilibrium"

    distance = abs(current_price - range_mid) / (range_high - range_low)

    if distance > 0.6:
        dist_label = "far"
    elif distance > 0.3:
        dist_label = "medium"
    else:
        dist_label = "near"

    profile["location"]["zone"] = zone
    profile["location"]["distance_from_mean"] = dist_label

    return profile
