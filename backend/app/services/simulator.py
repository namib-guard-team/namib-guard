"""Simulateurs IoT de démonstration : LifeBand, QrX16, CH2019 et environnement.

Toutes les valeurs produites ici sont des SIMULATIONS (flag simulated=True partout).
Les valeurs évoluent progressivement vers une cible propre au scénario, avec un bruit
modéré issu d'un générateur pseudo-aléatoire initialisé par une graine : un même
scénario rejoué avec la même graine produit exactement les mêmes données.
"""

import math
import random
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone

SCENARIOS = {
    "normal": {
        "label": "Situation normale",
        "description": "Marche régulière, mesures dans les normes.",
        "targets": {"heart_rate": 88, "body_temperature": 37.1, "activity": 55, "air_temperature": 36, "humidity": 14, "wind_speed": 12},
    },
    "heatstroke": {
        "label": "Coup de chaleur",
        "description": "Température extrême, la température corporelle monte.",
        "targets": {"heart_rate": 138, "body_temperature": 39.7, "activity": 30, "air_temperature": 46.5, "humidity": 8, "wind_speed": 6},
    },
    "snake": {
        "label": "Alerte serpent CH2019",
        "description": "Le capteur périmétrique détecte un serpent près du camp.",
        "targets": {"heart_rate": 112, "body_temperature": 37.3, "activity": 20, "air_temperature": 37, "humidity": 13, "wind_speed": 10},
    },
    "immobility": {
        "label": "Immobilité de l'explorateur",
        "description": "Plus aucun mouvement détecté par le LifeBand.",
        "targets": {"heart_rate": 64, "body_temperature": 37.0, "activity": 0, "air_temperature": 38, "humidity": 12, "wind_speed": 9},
    },
    "sensor_anomaly": {
        "label": "Anomalie capteur",
        "description": "Le LifeBand envoie une valeur impossible et perd la température.",
        "targets": {"heart_rate": 90, "body_temperature": 37.2, "activity": 50, "air_temperature": 37, "humidity": 13, "wind_speed": 11},
    },
}

SIM_MINUTES_PER_TICK = 3
WATER_CAPACITY_L = 20.0

# Camp de base près de Sossusvlei (coordonnées de démonstration).
CAMP = (-24.7275, 15.3427)
ROUTE = [
    (-24.7275, 15.3427), (-24.7350, 15.3200), (-24.7420, 15.2950), (-24.7380, 15.2700),
    (-24.7300, 15.2480), (-24.7180, 15.2300), (-24.7050, 15.2150),
]
DANGER_ZONES = [
    {"name": "Dunes instables", "latitude": -24.7470, "longitude": 15.2800, "radius_m": 900, "kind": "terrain"},
    {"name": "Zone à serpents signalée", "latitude": -24.7290, "longitude": 15.3460, "radius_m": 300, "kind": "snake"},
]
POINTS_OF_INTEREST = [
    {"name": "Camp de base", "latitude": CAMP[0], "longitude": CAMP[1], "kind": "camp"},
    {"name": "Point d'eau de secours", "latitude": -24.7380, "longitude": 15.2700, "kind": "water"},
    {"name": "Site d'observation scientifique", "latitude": -24.7180, "longitude": 15.2300, "kind": "science"},
]


@dataclass
class SimState:
    scenario: str = "normal"
    tick: int = 0
    heart_rate: float | None = 86.0
    body_temperature: float | None = 37.0
    activity: float = 55.0
    immobile_minutes: float = 0.0
    air_temperature: float = 35.0
    ground_temperature: float = 52.0
    humidity: float = 14.0
    wind_speed: float = 12.0
    water_l: float = 13.6
    food_percent: float = 74.0
    energy_percent: float = 41.0
    route_progress: float = 1.35  # position le long de ROUTE (index fractionnaire)
    qrx16_status: str = "following"  # following | stopped | returning | at_camp
    qrx16_battery: float = 78.0
    qrx16_progress: float = 1.25
    ch2019_status: str = "online"
    snake_detected: bool = False
    last_detection: str | None = None
    lifeband_status: str = "online"
    timestamp: str = ""
    history: list = field(default_factory=list)


def _point_on_route(progress: float) -> tuple[float, float]:
    progress = max(0.0, min(progress, len(ROUTE) - 1))
    i = int(math.floor(progress))
    if i >= len(ROUTE) - 1:
        return ROUTE[-1]
    frac = progress - i
    (a_lat, a_lon), (b_lat, b_lon) = ROUTE[i], ROUTE[i + 1]
    return (round(a_lat + (b_lat - a_lat) * frac, 6), round(a_lon + (b_lon - a_lon) * frac, 6))


class Simulator:
    def __init__(self, seed: int = 2026, start: datetime | None = None):
        self.seed = seed
        self.start = start or datetime.now(timezone.utc)
        self.reset()

    def reset(self) -> None:
        self.rng = random.Random(self.seed)
        self.state = SimState()
        self.state.timestamp = self.start.isoformat()
        self.history: deque = deque(maxlen=90)
        self.detections: deque = deque(maxlen=20)

    def set_scenario(self, name: str) -> None:
        if name not in SCENARIOS:
            raise ValueError(f"Scénario inconnu : {name}")
        self.state.scenario = name
        if name != "snake":
            self.state.snake_detected = False
        if name != "immobility":
            self.state.immobile_minutes = 0.0
        if name != "sensor_anomaly":
            self.state.lifeband_status = "online"
            if self.state.heart_rate is None or self.state.heart_rate > 230:
                self.state.heart_rate = 95.0
            if self.state.body_temperature is None:
                self.state.body_temperature = 37.2

    def _approach(self, current: float, target: float, rate: float, noise: float) -> float:
        return current + (target - current) * rate + self.rng.uniform(-noise, noise)

    def step(self) -> dict:
        s = self.state
        s.tick += 1
        now = self.start + timedelta(minutes=SIM_MINUTES_PER_TICK * s.tick)
        s.timestamp = now.isoformat()
        t = SCENARIOS[s.scenario]["targets"]

        if s.scenario == "sensor_anomaly":
            s.lifeband_status = "degraded"
            s.heart_rate = 300.0 if s.tick % 2 else 297.0  # valeur impossible : capteur saturé
            s.body_temperature = None  # trame perdue
        else:
            hr = s.heart_rate if s.heart_rate is not None and s.heart_rate <= 230 else 95.0
            bt = s.body_temperature if s.body_temperature is not None else 37.2
            s.heart_rate = round(self._approach(hr, t["heart_rate"], 0.25, 1.5), 1)
            s.body_temperature = round(self._approach(bt, t["body_temperature"], 0.2, 0.04), 2)

        s.activity = round(max(0.0, min(100.0, self._approach(s.activity, t["activity"], 0.35, 0 if t["activity"] == 0 else 3))), 1)
        if s.activity < 3:
            s.activity = 0.0
            s.immobile_minutes += SIM_MINUTES_PER_TICK
        else:
            s.immobile_minutes = 0.0

        s.air_temperature = round(self._approach(s.air_temperature, t["air_temperature"], 0.2, 0.3), 1)
        s.ground_temperature = round(min(75.0, s.air_temperature * 1.5), 1)
        s.humidity = round(max(1.0, self._approach(s.humidity, t["humidity"], 0.2, 0.5)), 1)
        s.wind_speed = round(max(0.0, self._approach(s.wind_speed, t["wind_speed"], 0.2, 1.0)), 1)

        # Ressources : la consommation d'eau dépend de la chaleur et de l'effort.
        water_rate = self.water_rate_l_per_hour()
        s.water_l = round(max(0.0, s.water_l - water_rate * SIM_MINUTES_PER_TICK / 60), 3)
        s.food_percent = round(max(0.0, s.food_percent - 0.03), 2)
        s.energy_percent = round(max(0.0, s.energy_percent - 0.05), 2)

        # Déplacements
        if s.activity > 10:
            s.route_progress = min(len(ROUTE) - 1, s.route_progress + 0.01 * s.activity / 50)
        if s.qrx16_status == "following":
            s.qrx16_progress += (max(0.0, s.route_progress - 0.08) - s.qrx16_progress) * 0.5
            s.qrx16_battery = round(max(0.0, s.qrx16_battery - 0.15), 2)
        elif s.qrx16_status == "returning":
            s.qrx16_progress = max(0.0, s.qrx16_progress - 0.15)
            s.qrx16_battery = round(max(0.0, s.qrx16_battery - 0.2), 2)
            if s.qrx16_progress == 0.0:
                s.qrx16_status = "at_camp"
        elif s.qrx16_status == "at_camp":
            s.qrx16_battery = round(min(100.0, s.qrx16_battery + 0.5), 2)

        # CH2019
        if s.scenario == "snake" and not s.snake_detected:
            s.snake_detected = True
            s.last_detection = s.timestamp
            self.detections.appendleft({"at": s.timestamp, "kind": "snake", "label": "Serpent détecté près du camp", "distance_m": 12})

        snap = self.snapshot()
        self.history.append({
            "timestamp": s.timestamp,
            "heart_rate": snap["health"]["heart_rate"],
            "body_temperature": snap["health"]["body_temperature"],
            "activity": s.activity,
            "air_temperature": s.air_temperature,
        })
        return snap

    def water_rate_l_per_hour(self) -> float:
        s = self.state
        return round(0.4 + max(0.0, s.air_temperature - 30) * 0.06 + s.activity * 0.008, 3)

    def qrx16_command(self, command: str) -> str:
        mapping = {"follow": "following", "stop": "stopped", "return_to_camp": "returning"}
        if command not in mapping:
            raise ValueError(f"Commande inconnue : {command}")
        if self.state.qrx16_battery <= 5 and command != "stop":
            raise ValueError("Batterie du robot trop faible pour se déplacer")
        self.state.qrx16_status = mapping[command]
        return self.state.qrx16_status

    def snapshot(self) -> dict:
        s = self.state
        explorer = _point_on_route(s.route_progress)
        robot = _point_on_route(s.qrx16_progress)
        water_percent = round(s.water_l / WATER_CAPACITY_L * 100, 1)
        rate = self.water_rate_l_per_hour()
        return {
            "simulated": True,
            "scenario": s.scenario,
            "scenario_label": SCENARIOS[s.scenario]["label"],
            "tick": s.tick,
            "timestamp": s.timestamp,
            "health": {
                "heart_rate": s.heart_rate,
                "body_temperature": s.body_temperature,
                "activity": s.activity,
                "immobile_minutes": s.immobile_minutes,
            },
            "environment": {
                "air_temperature": s.air_temperature,
                "ground_temperature": s.ground_temperature,
                "humidity": s.humidity,
                "wind_speed": s.wind_speed,
            },
            "resources": {
                "water_l": round(s.water_l, 2),
                "water_capacity_l": WATER_CAPACITY_L,
                "water_percent": water_percent,
                "water_consumption_l_per_hour": rate,
                "food_percent": s.food_percent,
                "energy_percent": s.energy_percent,
            },
            "positions": {
                "camp": {"latitude": CAMP[0], "longitude": CAMP[1]},
                "explorer": {"latitude": explorer[0], "longitude": explorer[1], "simulated": True},
                "qrx16": {"latitude": robot[0], "longitude": robot[1], "simulated": True},
            },
            "devices": {
                "lifeband": {"status": s.lifeband_status, "simulated": True},
                "qrx16": {"status": s.qrx16_status, "battery_percent": s.qrx16_battery, "simulated": True},
                "ch2019": {
                    "status": s.ch2019_status,
                    "snake_detected": s.snake_detected,
                    "last_detection": s.last_detection,
                    "detections": list(self.detections),
                    "simulated": True,
                },
            },
        }

    def export_state(self) -> dict:
        return asdict(self.state)
