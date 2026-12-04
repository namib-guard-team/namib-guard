"""Données de démonstration reproductibles (idempotent : ne recrée rien si déjà présent)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ConnectedDevice, Equipment, Mission, Resource, Sensor, Task, User

TASKS = [
    # (checklist, titre, obligatoire)
    ("exit", "Remplir les gourdes (au moins 3 L)", True),
    ("exit", "Charger le téléphone et la batterie externe", True),
    ("exit", "Tester la radio avec le QG", True),
    ("exit", "Prendre la trousse de secours", True),
    ("exit", "Vérifier que le robot QrX16 est prêt", True),
    ("exit", "Emporter des vivres pour la journée", True),
    ("exit", "Prendre le matériel de prélèvement", False),
    ("technical", "Nettoyer les panneaux solaires", True),
    ("technical", "Contrôler l'éolienne du camp", False),
    ("technical", "Vérifier le capteur périmétrique CH2019", True),
    ("technical", "Recharger le robot QrX16", False),
    ("scientific", "Relever la température du sable à midi", True),
    ("scientific", "Photographier les traces d'animaux", False),
    ("scientific", "Prélever un échantillon de sable", False),
    ("scientific", "Remplir le bilan de santé du soir", True),
]

EQUIPMENT = [
    ("Téléphone satellite", "communication", True, 82.0),
    ("Radio VHF", "communication", True, 64.0),
    ("Trousse de secours", "safety", True, None),
    ("Balise de détresse", "safety", True, 95.0),
    ("Gourdes", "supplies", True, None),
    ("Kit de prélèvement", "tools", False, None),
]


def seed(db: Session) -> Mission:
    mission = db.scalars(select(Mission).order_by(Mission.id)).first()
    if mission:
        return mission
    explorer = User(id=1, name="Explorateur", role="explorer")
    supervisor = User(id=2, name="QG Star Command", role="supervisor")
    db.add_all([explorer, supervisor])
    db.flush()
    mission = Mission(name="Seul dans le Namib", region="Namibie", explorer_id=1, day=4, total_days=12)
    db.add(mission)
    db.flush()
    db.add_all([
        Resource(mission_id=mission.id, kind="water", label="Eau", quantity=13.6, capacity=20, unit="L"),
        Resource(mission_id=mission.id, kind="food", label="Vivres", quantity=74, capacity=100, unit="%"),
        Resource(mission_id=mission.id, kind="energy", label="Énergie", quantity=41, capacity=100, unit="%"),
    ])
    for name, category, ready, battery in EQUIPMENT:
        db.add(Equipment(mission_id=mission.id, name=name, category=category, ready=ready, battery_percent=battery))
    for checklist, title, mandatory in TASKS:
        db.add(Task(mission_id=mission.id, checklist=checklist, title=title, mandatory=mandatory))
    devices = [
        ("LIFEBAND", "LifeBand", "wearable", ["heart_rate:bpm", "body_temperature:°C", "activity:%"]),
        ("QRX16", "Robot QrX16", "robot", ["battery:%", "position:gps"]),
        ("CH2019", "Capteur CH2019", "perimeter", ["presence:bool"]),
    ]
    for code, name, kind, sensors in devices:
        device = ConnectedDevice(code=code, name=name, kind=kind, status="online", simulated=True)
        db.add(device)
        db.flush()
        for spec in sensors:
            metric, unit = spec.split(":")
            db.add(Sensor(device_id=device.id, metric=metric, unit=unit))
    db.commit()
    return mission
