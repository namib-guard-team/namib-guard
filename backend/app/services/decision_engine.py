"""DecisionEngine : moteur de décision de sécurité.

Règle absolue : l'absence de donnée ne signifie JAMAIS l'absence de danger.
Chaque mesure est classée en trois états :
  - normal      : mesure disponible et physiquement plausible
  - invalid     : mesure reçue mais incohérente (exclue du calcul)
  - unavailable : mesure absente (jamais remplacée par une valeur rassurante)
"""

import math
from dataclasses import dataclass, field
from enum import Enum


class DataState(str, Enum):
    NORMAL = "normal"
    INVALID = "invalid"
    UNAVAILABLE = "unavailable"


LEVELS = ["low", "moderate", "high", "critical"]

# Plages physiquement plausibles : en dehors, la mesure est invalide.
PLAUSIBLE_RANGES: dict[str, tuple[float, float]] = {
    "heart_rate": (25, 230),
    "body_temperature": (32, 44),
    "activity": (0, 100),
    "air_temperature": (-10, 60),
    "ground_temperature": (-10, 85),
    "humidity": (0, 100),
    "wind_speed": (0, 200),
    "water_percent": (0, 100),
    "food_percent": (0, 100),
    "energy_percent": (0, 100),
    "immobile_minutes": (0, 10_000),
}

# Mesures indispensables pour pouvoir dire « Tout va bien ».
ESSENTIAL = ("heart_rate", "body_temperature", "air_temperature", "water_percent")

LABELS = {
    "heart_rate": "fréquence cardiaque",
    "body_temperature": "température corporelle",
    "air_temperature": "température extérieure",
    "water_percent": "réserve d'eau",
    "activity": "activité",
    "immobile_minutes": "durée d'immobilité",
    "energy_percent": "énergie",
    "food_percent": "vivres",
}


@dataclass
class Measurement:
    value: float | None
    state: DataState


@dataclass
class Factor:
    code: str
    level: str
    message: str
    advice: str


@dataclass
class Decision:
    level: str  # low | moderate | high | critical
    headline: str
    recommendation: str
    confidence: float
    data_complete: bool
    missing: list[str] = field(default_factory=list)
    invalid: list[str] = field(default_factory=list)
    factors: list[Factor] = field(default_factory=list)
    states: dict[str, str] = field(default_factory=dict)


def classify(metric: str, value: float | None) -> Measurement:
    if value is None:
        return Measurement(None, DataState.UNAVAILABLE)
    try:
        number = float(value)
    except (TypeError, ValueError):
        return Measurement(None, DataState.INVALID)
    if math.isnan(number):
        return Measurement(None, DataState.INVALID)
    low, high = PLAUSIBLE_RANGES.get(metric, (float("-inf"), float("inf")))
    if not low <= number <= high:
        return Measurement(number, DataState.INVALID)
    return Measurement(number, DataState.NORMAL)


def _max_level(a: str, b: str) -> str:
    return a if LEVELS.index(a) >= LEVELS.index(b) else b


class DecisionEngine:
    def evaluate(self, raw: dict[str, float | None], snake_detected: bool = False) -> Decision:
        measures = {metric: classify(metric, value) for metric, value in raw.items()}
        for metric in ESSENTIAL:
            measures.setdefault(metric, Measurement(None, DataState.UNAVAILABLE))

        def ok(metric: str) -> float | None:
            m = measures.get(metric)
            return m.value if m and m.state is DataState.NORMAL else None

        factors: list[Factor] = []
        bt = ok("body_temperature")
        if bt is not None:
            if bt >= 39.5:
                factors.append(Factor("heatstroke", "critical", "Coup de chaleur probable", "Arrêtez-vous à l'ombre, buvez et prévenez le QG."))
            elif bt >= 38.5:
                factors.append(Factor("heatstroke", "high", "Coup de chaleur possible", "Restez à l'ombre et hydratez-vous."))
            elif bt >= 37.8:
                factors.append(Factor("body_heat", "moderate", "Votre corps chauffe", "Ralentissez et buvez de l'eau."))
        hr = ok("heart_rate")
        if hr is not None:
            if hr >= 160 or hr <= 40:
                factors.append(Factor("heart_rate", "critical", "Rythme cardiaque anormal", "Arrêtez tout effort et contactez le QG."))
            elif hr >= 130:
                factors.append(Factor("heart_rate", "high", "Cœur très sollicité", "Faites une pause à l'ombre."))
            elif hr >= 115:
                factors.append(Factor("heart_rate", "moderate", "Effort soutenu", "Ralentissez le rythme."))
        air = ok("air_temperature")
        if air is not None:
            if air >= 45:
                factors.append(Factor("air_heat", "high", "Il fait extrêmement chaud", "Évitez de marcher au soleil."))
            elif air >= 40:
                factors.append(Factor("air_heat", "moderate", "Attention, il fait très chaud", "Buvez régulièrement."))
        water = ok("water_percent")
        if water is not None:
            if water <= 15:
                factors.append(Factor("water", "critical", "Eau presque épuisée", "Rentrez au camp ou appelez le robot."))
            elif water <= 30:
                factors.append(Factor("water", "high", "Réserve d'eau basse", "Prévoyez un ravitaillement."))
        immobile = ok("immobile_minutes")
        if immobile is not None:
            if immobile >= 20:
                factors.append(Factor("immobility", "critical", "Aucun mouvement depuis longtemps", "Le QG va vous contacter. Répondez si vous le pouvez."))
            elif immobile >= 10:
                factors.append(Factor("immobility", "high", "Vous ne bougez plus", "Tout va bien ? Bougez ou répondez au QG."))
        if snake_detected:
            factors.append(Factor("snake", "critical", "Serpent détecté près du camp", "Restez immobile, puis éloignez-vous lentement."))

        level = "low"
        for f in factors:
            level = _max_level(level, f.level)

        missing = [m for m, v in measures.items() if v.state is DataState.UNAVAILABLE]
        invalid = [m for m, v in measures.items() if v.state is DataState.INVALID]
        essential_problems = [m for m in ESSENTIAL if measures[m].state is not DataState.NORMAL]
        data_complete = not essential_problems
        valid_count = sum(1 for v in measures.values() if v.state is DataState.NORMAL)
        confidence = round(valid_count / len(measures), 2) if measures else 0.0

        if not data_complete:
            # Danger non écarté : on ne peut pas rassurer, on monte au moins en vigilance.
            level = _max_level(level, "moderate")
            labels = ", ".join(LABELS.get(m, m) for m in essential_problems)
            factors.append(
                Factor(
                    "data_unavailable",
                    "moderate",
                    "Une vérification est nécessaire",
                    f"Données manquantes ou invalides : {labels}. Le danger ne peut pas être écarté.",
                )
            )

        top = max(factors, key=lambda f: LEVELS.index(f.level)) if factors else None
        if top is None:
            headline, recommendation = "Tout va bien", "Continuez, et pensez à boire régulièrement."
        else:
            headline, recommendation = top.message, top.advice

        return Decision(
            level=level,
            headline=headline,
            recommendation=recommendation,
            confidence=confidence,
            data_complete=data_complete,
            missing=missing,
            invalid=invalid,
            factors=factors,
            states={m: v.state.value for m, v in measures.items()},
        )
