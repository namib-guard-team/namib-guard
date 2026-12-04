# NG-007 : Diagrammes UML et modèle de données

**Projet :** NAMIB GUARD, Nuit de l'Info 2026
**Issue :** NG-007

Ce document décrit le modèle de données réellement implémenté dans `backend/app/models/entities.py` (SQLAlchemy 2), ainsi que les principaux flux entre composants.

## 1. Vue d'ensemble des entités

| Entité | Table | Rôle |
|---|---|---|
| User | `users` | Explorateur ou superviseur (QG) |
| Mission | `missions` | Mission d'exploration en cours (jour, durée, statut) |
| Task | `tasks` | Tâche d'une liste de vérification : scientifique, technique ou sortie |
| Resource | `resources` | Eau, vivres, énergie |
| Equipment | `equipment` | Matériel emporté (radio, trousse de secours...) |
| ConnectedDevice | `connected_devices` | LifeBand, robot QrX16, capteur CH2019 |
| Sensor | `sensors` | Capteur porté par un objet connecté |
| SensorReading | `sensor_readings` | Mesure brute horodatée, avec son état de validation |
| HealthStatus | `health_status` | Synthèse physiologique de l'explorateur |
| WeatherReading | `weather_readings` | Relevé météo (Open-Meteo ou simulation) |
| Position | `positions` | Position de l'explorateur ou du robot |
| RiskAssessment | `risk_assessments` | Résultat du DecisionEngine |
| Alert | `alerts` | Alerte avec gravité et statut |
| DataAnomaly | `data_anomalies` | Anomalie détectée par le DataValidator |
| ValidationDecision | `validation_decisions` | Décision tracée sur une anomalie |
| MissionEvent | `mission_events` | Journal de mission (historique) |

## 2. Diagramme de classes

```mermaid
classDiagram
    class User {
        +int id
        +str name
        +str role
    }
    class Mission {
        +int id
        +str name
        +str region
        +int day
        +int total_days
        +str status
        +datetime started_at
    }
    class Task {
        +int id
        +str title
        +str checklist
        +bool mandatory
        +bool completed
        +datetime completed_at
        +str created_by
    }
    class Resource {
        +int id
        +str kind
        +float quantity
        +float capacity
        +str unit
        +float consumption_per_hour
    }
    class Equipment {
        +int id
        +str name
        +str category
        +bool ready
        +float battery_percent
    }
    class ConnectedDevice {
        +int id
        +str code
        +str name
        +str kind
        +str status
        +float battery_percent
        +bool simulated
    }
    class Sensor {
        +int id
        +str metric
        +str unit
    }
    class SensorReading {
        +int id
        +str device_code
        +str metric
        +float value
        +str validation_status
        +bool simulated
        +datetime recorded_at
    }
    class HealthStatus {
        +int id
        +float heart_rate
        +float body_temperature
        +float activity
        +str validation_status
        +bool simulated
    }
    class WeatherReading {
        +float temperature
        +float ground_temperature
        +float humidity
        +float wind_speed
        +str source
    }
    class Position {
        +str subject
        +float latitude
        +float longitude
        +bool simulated
    }
    class RiskAssessment {
        +str level
        +str headline
        +str recommendation
        +float confidence
        +list missing
        +list factors
    }
    class Alert {
        +int id
        +str code
        +str title
        +str severity
        +str status
        +str source
        +str resolution_note
    }
    class DataAnomaly {
        +int id
        +str run_id
        +str kind
        +float original_value
        +float proposed_value
        +str proposed_action
        +str explanation
        +str status
    }
    class ValidationDecision {
        +int id
        +str decision
        +str reason
        +int decided_by
        +datetime decided_at
    }
    class MissionEvent {
        +str category
        +str message
        +str actor
        +datetime created_at
    }

    User "1" --> "0..*" Mission : explore
    User "1" --> "0..*" HealthStatus : mesuré
    Mission "1" *-- "0..*" Task
    Mission "1" *-- "0..*" Resource
    Mission "1" *-- "0..*" Equipment
    Mission "1" *-- "0..*" Alert
    Mission "1" *-- "0..*" MissionEvent
    ConnectedDevice "1" *-- "1..*" Sensor
    Sensor "1" --> "0..*" SensorReading
    DataAnomaly "1" --> "0..*" ValidationDecision
```

## 3. Énumérations

| Champ | Valeurs |
|---|---|
| `User.role` | `explorer`, `supervisor` |
| `Task.checklist` | `scientific`, `technical`, `exit` |
| `Resource.kind` | `water`, `food`, `energy` |
| `ConnectedDevice.code` | `LIFEBAND`, `QRX16`, `CH2019` |
| `SensorReading.validation_status` | `normal`, `invalid`, `unavailable` |
| `Alert.severity` | `info`, `warning`, `high`, `critical` |
| `Alert.status` | `active`, `acknowledged`, `resolved` |
| `DataAnomaly.kind` | `duplicate`, `outlier`, `missing` |
| `DataAnomaly.status` | `pending`, `accepted`, `rejected`, `review` |
| `ValidationDecision.decision` | `accept`, `reject`, `review` |
| `RiskAssessment.level` | `low`, `moderate`, `high`, `critical` |

## 4. Règle critique dans le modèle

Une mesure absente est stockée avec `value = NULL` et `validation_status = "unavailable"`. Elle n'est jamais remplacée par zéro ou par une valeur normale. Une mesure impossible (par exemple 300 bpm) est conservée telle quelle avec `validation_status = "invalid"`, puis exclue du calcul du risque.

## 5. Diagramme de séquence : cycle de surveillance

```mermaid
sequenceDiagram
    participant S as Simulateur (LifeBand, QrX16, CH2019)
    participant M as MonitoringService
    participant D as DecisionEngine
    participant DB as Base de données
    participant W as WebSocket
    participant F as Frontend (Explorer et QG)

    loop toutes les 2 secondes
        M->>S: step()
        S-->>M: snapshot (simulated = true)
        M->>D: evaluate(mesures, serpent détecté ?)
        D-->>M: niveau, message, confiance, données manquantes
        M->>DB: SensorReading, HealthStatus, Position, RiskAssessment
        M->>DB: nouvelles Alert si risque élevé ou critique
        M->>W: monitoring_update
        W-->>F: mise à jour du cockpit
        M->>W: new_alert
        W-->>F: affichage de l'alerte
    end
```

## 6. Diagramme de séquence : gestion d'une alerte

```mermaid
sequenceDiagram
    participant E as Explorateur
    participant API as Backend FastAPI
    participant DB as Base de données
    participant Q as Superviseur QG

    E->>API: POST /api/v1/sos
    API->>DB: Alert (critical, active) + MissionEvent
    API-->>E: 201, demande transmise (démonstration)
    API-->>Q: new_alert (WebSocket /ws/alerts)
    Q->>API: PATCH /api/v1/alerts/{id} status=acknowledged
    API->>DB: statut acquitté + MissionEvent
    Q->>API: PATCH /api/v1/alerts/{id} status=resolved, note
    API->>DB: statut résolu + justification + MissionEvent
```

## 7. Diagramme de cas d'utilisation

```mermaid
flowchart LR
    E((Explorateur))
    Q((Superviseur QG))
    IA((Client IA via MCP))

    E --- UC1[Consulter le cockpit]
    E --- UC2[Cocher les listes de vérification]
    E --- UC3[Préparer une sortie]
    E --- UC4[Envoyer un SOS]
    E --- UC5[Commander le robot QrX16]
    Q --- UC1
    Q --- UC6[Acquitter ou résoudre une alerte]
    Q --- UC7[Valider une anomalie de données]
    Q --- UC8[Consulter l'historique de mission]
    IA --- UC9[Lire santé, ressources, météo, alertes]
    IA --- UC10[Créer une tâche avec confirmation]
```

## 8. Initialisation

Les tables sont créées au démarrage du backend (`create_all`, opération non destructive). Les données de démonstration (mission « Seul dans le Namib », 15 tâches, 6 équipements, 3 objets connectés) sont chargées une seule fois par `backend/app/services/seed.py`.
