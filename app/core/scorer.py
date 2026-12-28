
from app.core.config import config


def calculate_score(signals):
    """Calculate the weighted threat score."""

    weights = config["weights"]
    thresholds = config["thresholds"]

    score = 0

    for signal, active in signals.items():

        if active:
            score += weights.get(signal, 0)

    score = min(score, 100)

    if score >= thresholds["critical_score"]:
        level = "CRITICAL"

    elif score >= thresholds["warning_score"]:
        level = "WARNING"

    else:
        level = "NORMAL"

    return {
        "score": score,
        "level": level
    }
