"""DataValidator (défi Data Detective).

Détecte doublons, valeurs aberrantes et données manquantes dans une série de mesures,
explique chaque anomalie et propose une correction. Les données originales ne sont
jamais modifiées : on produit une copie corrigée pour la comparaison avant/après.
Une donnée manquante n'est jamais « inventée » : elle part en vérification.
"""

import random
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from app.services.decision_engine import PLAUSIBLE_RANGES

UNITS = {"heart_rate": "bpm", "body_temperature": "°C", "air_temperature": "°C", "water_percent": "%"}


@dataclass
class Record:
    ref: str
    metric: str
    value: float | None
    recorded_at: datetime


@dataclass
class Finding:
    record_ref: str
    metric: str
    kind: str  # duplicate | outlier | missing
    original_value: float | None
    proposed_value: float | None
    proposed_action: str  # drop | replace | review
    explanation: str


@dataclass
class ValidationReport:
    findings: list[Finding] = field(default_factory=list)
    before: dict = field(default_factory=dict)
    after: dict = field(default_factory=dict)
    corrected: list[Record] = field(default_factory=list)


def _stats(records: list[Record]) -> dict:
    values = [r.value for r in records if r.value is not None]
    return {
        "count": len(records),
        "missing": sum(1 for r in records if r.value is None),
        "mean": round(statistics.fmean(values), 2) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
    }


class DataValidator:
    def __init__(self, z_threshold: float = 3.5):
        self.z_threshold = z_threshold

    def validate(self, records: list[Record]) -> ValidationReport:
        report = ValidationReport()
        seen: dict[tuple, str] = {}
        kept: list[Record] = []

        # 1. Doublons : même métrique, même horodatage, même valeur.
        for r in records:
            key = (r.metric, r.recorded_at.isoformat(), r.value)
            if key in seen:
                report.findings.append(
                    Finding(r.ref, r.metric, "duplicate", r.value, None, "drop",
                            f"Mesure identique à {seen[key]} (même heure, même valeur). Elle compterait deux fois.")
                )
                continue
            seen[key] = r.ref
            kept.append(r)

        by_metric: dict[str, list[Record]] = {}
        for r in kept:
            by_metric.setdefault(r.metric, []).append(r)

        corrected: list[Record] = []
        for metric, series in by_metric.items():
            series.sort(key=lambda r: r.recorded_at)
            values = [r.value for r in series if r.value is not None]
            median = statistics.median(values) if values else None
            mad = statistics.median([abs(v - median) for v in values]) if values else 0
            low, high = PLAUSIBLE_RANGES.get(metric, (float("-inf"), float("inf")))
            unit = UNITS.get(metric, "")

            for i, r in enumerate(series):
                if r.value is None:
                    report.findings.append(
                        Finding(r.ref, metric, "missing", None, None, "review",
                                "Aucune valeur reçue. On ne la remplace pas : une absence de donnée n'est pas une absence de danger.")
                    )
                    corrected.append(r)
                    continue
                impossible = not low <= r.value <= high
                robust_z = 0.6745 * abs(r.value - median) / mad if mad else 0.0
                if impossible or robust_z > self.z_threshold:
                    neighbours = [
                        s.value for s in series[max(0, i - 2): i + 3]
                        if s is not r and s.value is not None and low <= s.value <= high
                    ]
                    proposal = round(statistics.median(neighbours), 1) if neighbours else None
                    reason = (
                        f"{r.value} {unit} est physiquement impossible (plage attendue {low} à {high} {unit})."
                        if impossible
                        else f"{r.value} {unit} s'écarte fortement des mesures voisines (médiane {round(median, 1)} {unit})."
                    )
                    action = "replace" if proposal is not None else "review"
                    report.findings.append(
                        Finding(r.ref, metric, "outlier", r.value, proposal, action,
                                reason + (f" Valeur proposée : {proposal} {unit} (médiane des voisines)." if proposal is not None else ""))
                    )
                    corrected.append(Record(r.ref, metric, proposal, r.recorded_at))
                    continue
                corrected.append(r)

        report.before = {m: _stats([r for r in records if r.metric == m]) for m in by_metric}
        report.after = {m: _stats([r for r in corrected if r.metric == m]) for m in by_metric}
        report.corrected = corrected
        return report


def demo_dataset(seed: int = 42) -> list[Record]:
    """Jeu de données reproductible : relevés LifeBand avec anomalies injectées."""
    rng = random.Random(seed)
    start = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    records: list[Record] = []
    for i in range(12):
        t = start + timedelta(minutes=5 * i)
        records.append(Record(f"HR-{i:02d}", "heart_rate", round(92 + rng.uniform(-6, 6)), t))
        records.append(Record(f"BT-{i:02d}", "body_temperature", round(37.2 + i * 0.05 + rng.uniform(-0.1, 0.1), 1), t))
    records[6] = Record("HR-03", "heart_rate", 300, records[6].recorded_at)  # capteur saturé
    records[13] = Record("BT-06", "body_temperature", None, records[13].recorded_at)  # trame perdue
    records[17] = Record("BT-08", "body_temperature", 41.9, records[17].recorded_at)  # pic isolé
    records.append(Record("HR-07b", "heart_rate", records[14].value, records[14].recorded_at))  # doublon réseau
    return records
