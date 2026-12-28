
from app.core.scorer import calculate_score


def test_normal_score():

    result = calculate_score({})

    assert result["score"] == 0
    assert result["level"] == "NORMAL"


def test_warning_score():

    result = calculate_score({
        "rapid_encryption": True
    })

    assert result["score"] == 40
    assert result["level"] == "WARNING"


def test_critical_boundary():

    result = calculate_score({
        "rapid_encryption": True,
        "mass_rename": True
    })

    assert result["score"] == 70
    assert result["level"] == "CRITICAL"


def test_critical_score():

    result = calculate_score({
        "rapid_encryption": True,
        "mass_rename": True,
        "high_entropy": True
    })

    assert result["score"] == 95
    assert result["level"] == "CRITICAL"


def test_maximum_score():

    result = calculate_score({
        "rapid_encryption": True,
        "mass_rename": True,
        "high_entropy": True,
        "cpu_spike": True,
        "unknown_process": True
    })

    assert result["score"] == 100


def test_inactive_signal():

    result = calculate_score({
        "mass_rename": False
    })

    assert result["score"] == 0


def test_unknown_signal():

    result = calculate_score({
        "invalid_signal": True
    })

    assert result["score"] == 0
