# chart_interpreter.py

from logic_engine.market_structure.structure_detector import update_structure_profile
from logic_engine.momentum.momentum_detector import update_momentum_profile
from logic_engine.volatility.volatility_detector import update_volatility_profile
from logic_engine.location.location_detector import update_location_profile
from logic_engine.rejection.rejection_detector import update_rejection_profile
from logic_engine.choch_bos.choch_bos_detector import update_choch_bos_profile
from logic_engine.liquidity.liquidity_detector import update_liquidity_profile
from logic_engine.market_phase.market_phase_detector import update_market_phase_profile


def create_empty_chart_profile():
    """
    Creates an empty Chart_Profile template
    which all modules will update.
    """

    return {

        "direction": None,

        "structure": {
            "type": None,
            "strength": None,
            "age": None,
            "violation": None
        },

        "market_phase": {
            "phase": None,
            "trend_quality": None,
            "trend_maturity": None
        },

        "momentum": {
            "direction": None,
            "strength": None,
            "consistency": None,
            "impulse_strength": None,
            "pullback_strength": None
        },

        "volatility": {
            "level": None,
            "state": None,
            "candle_size": None
        },

        "liquidity": {
            "side": None,
            "taken": None,
            "type": None
        },

        "rejection_acceptance": {
            "rejection_strength": None,
            "acceptance_strength": None
        },

        "location": {
            "zone": None,
            "distance_from_mean": None
        }
    }


def interpret_chart(image_path):
    """
    Main chart interpreter:
    - creates empty profile
    - runs all detectors
    - returns filled Chart_Profile
    """

    # 1️⃣ Create empty profile
    profile = create_empty_chart_profile()

    # 2️⃣ Market structure detection
    profile = update_structure_profile(profile, image_path)
    
    profile = update_choch_bos_profile(profile, image_path)


    profile = update_location_profile(profile, image_path)

    profile = update_rejection_profile(profile, image_path)

    profile = update_market_phase_profile(profile)


    # 3️⃣ Momentum detection
    profile = update_momentum_profile(profile, image_path)
    
    profile = update_liquidity_profile(profile, image_path)

    
    profile = update_volatility_profile(profile, image_path)

    # 🔜 Next modules will be added here:
    # profile = update_volatility_profile(profile, image_path)
    # profile = update_liquidity_profile(profile, image_path)
    # profile = update_location_profile(profile, image_path)

    return profile


# ─────────────────────────────
# TEST RUN (DIRECT EXECUTION)
# ─────────────────────────────
if __name__ == "__main__":
    import json

    chart_path = "data/raw/chart1.png"

    result = interpret_chart(chart_path)
    print(json.dumps(result, indent=2))
