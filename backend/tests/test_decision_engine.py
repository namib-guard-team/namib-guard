"""Règle critique : normal / invalide / indisponible. Une absence de donnée n'est jamais rassurante."""

from app.services.decision_engine import DataState, DecisionEngine, classify

NORMAL = {"heart_rate": 85, "body_temperature": 37.0, "air_temperature": 34, "water_percent": 70, "activity": 50}


def test_classify_three_states():
    assert classify("heart_rate", 80).state is DataState.NORMAL
    assert classify("heart_rate", 300).state is DataState.INVALID
    assert classify("heart_rate", None).state is DataState.UNAVAILABLE
    assert classify("heart_rate", float("nan")).state is DataState.INVALID
    assert classify("heart_rate", "abc").state is DataState.INVALID


def test_normal_data_gives_all_good():
    d = DecisionEngine().evaluate(NORMAL)
    assert d.level == "low"
    assert d.headline == "Tout va bien"
    assert d.data_complete is True
    assert d.confidence == 1.0


def test_unavailable_data_is_never_reassuring():
    data = {**NORMAL, "body_temperature": None}
    d = DecisionEngine().evaluate(data)
    assert d.headline != "Tout va bien"
    assert d.level != "low"
    assert d.data_complete is False
    assert "body_temperature" in d.missing
    assert d.confidence < 1.0


def test_missing_essential_metric_counts_as_unavailable():
    data = {k: v for k, v in NORMAL.items() if k != "water_percent"}
    d = DecisionEngine().evaluate(data)
    assert "water_percent" in d.missing
    assert d.headline == "Une vérification est nécessaire"


def test_invalid_data_is_excluded_not_used():
    data = {**NORMAL, "heart_rate": 300}
    d = DecisionEngine().evaluate(data)
    assert "heart_rate" in d.invalid
    assert d.states["heart_rate"] == "invalid"
    # 300 bpm ne doit pas être interprété comme une vraie tachycardie...
    assert all(f.code != "heart_rate" for f in d.factors)
    # ...mais ne doit pas non plus rassurer.
    assert d.headline != "Tout va bien"


def test_heatstroke_is_critical():
    d = DecisionEngine().evaluate({**NORMAL, "body_temperature": 39.8, "heart_rate": 140})
    assert d.level == "critical"
    assert "chaleur" in d.headline.lower()


def test_snake_detection_is_critical():
    d = DecisionEngine().evaluate(NORMAL, snake_detected=True)
    assert d.level == "critical"
    assert "Serpent" in d.headline


def test_immobility_and_low_water():
    d = DecisionEngine().evaluate({**NORMAL, "immobile_minutes": 25, "water_percent": 12})
    codes = {f.code for f in d.factors}
    assert {"immobility", "water"} <= codes
    assert d.level == "critical"
