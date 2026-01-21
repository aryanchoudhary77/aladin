import cv2
import numpy as np

def update_rejection_profile(profile, image_path):
    """
    Determines rejection vs acceptance
    using wick dominance approximation.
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

    wick_ratios = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)

        if h < 40 or w > 20:
            continue

        body = h * 0.6
        wick = h - body
        wick_ratios.append(wick / h)

    if len(wick_ratios) < 5:
        profile["rejection_acceptance"]["rejection_strength"] = "unknown"
        profile["rejection_acceptance"]["acceptance_strength"] = "unknown"
        return profile

    avg_wick = np.mean(wick_ratios)

    if avg_wick > 0.55:
        rejection = "strong"
        acceptance = "weak"
    elif avg_wick > 0.35:
        rejection = "medium"
        acceptance = "medium"
    else:
        rejection = "weak"
        acceptance = "strong"

    profile["rejection_acceptance"]["rejection_strength"] = rejection
    profile["rejection_acceptance"]["acceptance_strength"] = acceptance

    return profile
