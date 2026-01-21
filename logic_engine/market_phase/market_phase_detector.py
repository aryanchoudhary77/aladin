def update_market_phase_profile(profile):
    """
    Determines market phase and narrative
    using already computed profile fields.
    """

    direction = profile.get("direction")
    structure = profile["structure"]["type"]
    momentum_strength = profile["momentum"]["strength"]
    volatility_state = profile["volatility"]["state"]
    liquidity_taken = profile["liquidity"]["taken"]
    choch = profile.get("warnings", {}).get("choch", False)
    bos = profile.get("warnings", {}).get("bos", False)
    location = profile["location"]["zone"]

    phase = "unknown"
    trend_quality = "unknown"
    trend_maturity = "unknown"

    # ───────────── PHASE LOGIC ─────────────
    if choch:
        phase = "transition"
        trend_quality = "weak"
        trend_maturity = "late"

    elif structure in ["HH-HL", "LL-LH"] and momentum_strength == "high":

       if volatility_state == "expanding":
        phase = "trend"
        trend_quality = "clean"
        trend_maturity = "mid"

       else:
        phase = "trend_pause"
        trend_quality = "controlled"
        trend_maturity = "mid"


    elif liquidity_taken and volatility_state == "expanding":
        phase = "expansion"
        trend_quality = "aggressive"
        trend_maturity = "early"

    else:
        phase = "range"
        trend_quality = "choppy"
        trend_maturity = "unknown"

    # ───────────── UPDATE PROFILE ─────────────
    profile["market_phase"]["phase"] = phase
    profile["market_phase"]["trend_quality"] = trend_quality
    profile["market_phase"]["trend_maturity"] = trend_maturity

    # ───────────── NARRATIVE ─────────────
    narrative = []

    if direction:
        narrative.append(f"Market is {direction}")

    if phase == "trend":
        narrative.append(f"in a {trend_maturity} {trend_quality} trend")

    if liquidity_taken:
        narrative.append("after liquidity sweep")

    if choch:
        narrative.append("with change of character")

    profile["market_phase"]["narrative"] = " ".join(narrative)

    return profile
