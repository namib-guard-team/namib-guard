# NAMIB GUARD — Architecture technique

**Projet :** Nuit de l'Info  
**Issue :** NG-006 — Architecture technique  
**Version :** 1.0  
**Statut :** Architecture cible du MVP

---

## 1. Présentation générale

NAMIB GUARD est une application web multiplateforme destinée à assister un explorateur évoluant dans les conditions extrêmes du désert du Namib.

L'application centralise les informations nécessaires à sa sécurité et au suivi de sa mission :

- Surveillance de la santé et de l'activité de l'explorateur.
- Suivi de l'environnement et des conditions météorologiques.
- Gestion des ressources : eau, vivres et énergie.
- Surveillance des équipements et objets connectés.
- Gestion des check-lists et des tâches.
- Détection et gestion des alertes.
- Transmission des informations au centre de supervision (QG).

L'interface doit rester simple, lisible et utilisable sur smartphone, même en situation de fatigue.

## 2. Architecture générale

L'application repose sur une architecture en plusieurs composants indépendants :

1. **Frontend :** interface utilisateur React.
2. **Backend :** API Python avec FastAPI.
3. **Base de données :** PostgreSQL, avec SQLite comme solution de développement local.
4. **Serveur MCP :** interface permettant à une IA d'utiliser les fonctionnalités autorisées de l'application.
5. **Package Litha Loader :** composant JavaScript autonome de chargement.

### Schéma général

```mermaid
flowchart TD
    E[Explorateur] --> F[Frontend React]
    S[Superviseur QG] --> F
    F -->|API REST / WebSocket| B[Backend FastAPI]
    B --> D[(Base de données)]
    B --> W[Open-Meteo]
    B --> I[Simulateurs IoT]
    M[Client IA] --> MCP[Serveur MCP]
    MCP -->|API REST sécurisée| B
    F --> L[Litha Loader]
```

Le frontend ne communique pas directement avec la base de données. Toutes les opérations passent par le backend.

## 3. Technologies utilisées

| Composant | Technologie | Responsabilité |
|---|---|---|
| Frontend | React | Interface utilisateur |
| Langage frontend | TypeScript | Typage et fiabilité |
| Build frontend | Vite | Développement et compilation |
| Style | Tailwind CSS | Interface responsive |
| Navigation | React Router | Gestion des pages |
| Graphiques | Recharts | Visualisation des mesures |
| Cartographie | Leaflet / OpenStreetMap | Affichage de la position |
| PWA | vite-plugin-pwa | Installation et mode hors ligne |
| Backend | Python / FastAPI | API et logique métier |
| Validation | Pydantic | Validation des données |
| ORM | SQLAlchemy | Accès aux données |
| Base de données | PostgreSQL | Stockage principal |
| Base locale | SQLite | Développement et fallback |
| Temps réel | WebSockets | Monitoring et alertes |
| Météo | Open-Meteo | Données météorologiques |
| Serveur IA | FastMCP | Exposition des outils MCP |
| Loader | JavaScript / CSS natifs | Chargement réutilisable |
| Tests backend | Pytest | Tests Python |
| Tests frontend | Vitest | Tests TypeScript |
| Tests navigateur | Playwright | Tests de bout en bout |
| Conteneurs | Docker Compose | Environnement reproductible |

## 4. Organisation du monorepo

```text
namib-guard/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── mcp-server/
│   ├── server.py
│   ├── tools/
│   └── requirements.txt
│
├── packages/
│   └── litha-loader/
│       ├── src/
│       ├── styles/
│       ├── package.json
│       └── README.md
│
├── docs/
│   └── 04-architecture.md
│
├── docker-compose.yml
└── README.md
```

Chaque dossier possède une responsabilité distincte afin de faciliter le travail en équipe et la maintenance.

## 5. Architecture du backend

Le backend suit une architecture en couches.

| Couche | Responsabilité |
|---|---|
| api/ | Reçoit les requêtes HTTP et expose les endpoints |
| schemas/ | Définit et valide les formats des données |
| models/ | Représente les entités de la base de données |
| repositories/ | Effectue les opérations de lecture et d'écriture |
| services/ | Contient les règles métier |
| core/ | Contient la configuration, la sécurité et les composants communs |

### Circulation d'une requête

```mermaid
flowchart TD
    A[Requête utilisateur] --> B[API FastAPI]
    B --> C[Validation Pydantic]
    C --> D[Service métier]
    D --> E[Repository]
    E --> F[(Base de données)]
    F --> E
    E --> D
    D --> B
    B --> G[Réponse JSON]
```

Les règles métier ne doivent pas être placées directement dans les routes API.

## 6. Modèle de données

Les principales entités métier sont :

| Entité | Rôle |
|---|---|
| User | Utilisateur et rôle |
| Mission | Mission de l'explorateur |
| Task | Tâche et check-list |
| Resource | Eau, vivres et énergie |
| Equipment | État des équipements |
| ConnectedDevice | LifeBand, QrX16 et CH2019 |
| Sensor | Capteur associé à un équipement |
| SensorReading | Mesure reçue d'un capteur |
| HealthStatus | État physiologique |
| WeatherReading | Données météorologiques |
| Position | Coordonnées géographiques |
| DataAnomaly | Anomalie détectée |
| ValidationDecision | Décision de validation d'une donnée |
| RiskAssessment | Évaluation du risque |
| Alert | Alerte et état de traitement |

### Relations principales

- Un utilisateur peut participer à une mission.
- Une mission contient plusieurs tâches.
- Une mission utilise plusieurs ressources et équipements.
- Un équipement connecté peut posséder plusieurs capteurs.
- Un capteur produit plusieurs mesures.
- Une mesure peut être associée à une anomalie.
- Une anomalie peut faire l'objet d'une décision de validation.
- Une mission peut générer plusieurs alertes et évaluations de risque.

### Rôles utilisateurs

**Explorer :**
- Consulte son cockpit.
- Suit ses ressources et sa santé.
- Consulte et réalise ses check-lists.
- Reçoit les alertes.
- Peut déclencher un SOS.

**Supervisor :**
- Supervise les missions.
- Consulte les informations de l'explorateur.
- Acquitte les alertes.
- Suit les anomalies et les décisions de validation.

## 7. Contrat principal de l'API

Toutes les routes REST sont préfixées par `/api/v1`.

### Endpoints principaux

| Méthode | Endpoint | Fonction |
|---|---|---|
| GET | /api/v1/health | État du service |
| GET | /api/v1/dashboard | Tableau de bord |
| GET | /api/v1/resources | Ressources |
| GET | /api/v1/weather | Météo |
| GET | /api/v1/alerts | Alertes |
| GET | /api/v1/mission | Mission active |
| GET | /api/v1/risk-assessment | Évaluation du risque |
| POST | /api/v1/tasks | Création d'une tâche |
| PATCH | /api/v1/alerts/{id}/acknowledge | Acquittement d'une alerte |

### Format de réponse du dashboard

```json
{
  "explorer_id": 1,
  "mission_day": 4,
  "health": {
    "heart_rate": 95,
    "body_temperature": 37.8,
    "activity": "active",
    "simulated": true
  },
  "environment": {
    "temperature": 42,
    "humidity": 18,
    "wind_speed": 15
  },
  "resources": {
    "water_percent": 65,
    "food_percent": 80,
    "energy_percent": 72
  },
  "position": {
    "latitude": -24.0,
    "longitude": 15.0
  },
  "risk": {
    "level": "moderate",
    "recommendation": "Hydratation et surveillance",
    "simulated": true
  }
}
```

Les valeurs ci-dessus sont uniquement un exemple de structure et ne représentent pas des mesures réelles.

## 8. Communications en temps réel et objets connectés

Deux WebSockets sont prévus :

- `/ws/monitoring` : transmission des mesures de surveillance.
- `/ws/alerts` : transmission des alertes.

Les objets connectés virtuels sont :

| Objet | Fonction |
|---|---|
| LifeBand | Suit l'activité et les paramètres physiologiques |
| QrX16 | Robot assistant et soutien au déplacement |
| CH2019 | Détection périmétrique, notamment des serpents |

Les simulateurs doivent permettre de reproduire différents scénarios : fonctionnement normal, coup de chaleur, immobilité, alerte périmétrique et anomalie de capteur.

Les données simulées doivent être clairement identifiées comme telles.

## 9. Moteur de décision et sécurité des données

Le moteur de décision (DecisionEngine) constitue un composant critique.

Il doit impérativement distinguer trois états :

1. **NORMAL :** donnée reçue et jugée valide.
2. **INVALID :** donnée reçue mais incohérente ou invalide.
3. **UNAVAILABLE :** donnée absente, indisponible ou non reçue.

Une donnée indisponible ne signifie jamais qu'il n'existe aucun danger.

Une absence de mesure critique doit donc être signalée et ne doit pas conduire à une décision de sécurité rassurante.

### Contrôle des données

Le DataValidator permet notamment de détecter :
- Les valeurs aberrantes.
- Les données manquantes.
- Les doublons.
- Les incohérences entre mesures.

Les décisions de correction sont enregistrées dans ValidationDecision avec le choix de l'utilisateur et son motif.

## 10. Serveur MCP et intelligence artificielle

Le serveur MCP est développé en Python avec FastMCP.

Il communique avec le backend via les endpoints REST existants.

Le point d'entrée local utilise le transport MCP stdio. Depuis la racine du dépôt :

```bash
python -m pip install -r mcp-server/requirements.txt
python mcp-server/server.py
```

Le client MCP lance cette commande et peut fournir les variables suivantes :

- `NG_API_BASE_URL` définit l'URL de base de l'API, avec le préfixe `/api/v1/`.
  La valeur par défaut est `http://127.0.0.1:8000/api/v1/`.
- `NG_API_TOKEN` fournit, si nécessaire, le jeton Bearer d'un compte de l'API.
  Configure-le dans l'environnement du client MCP.

Le serveur ouvre un client HTTP au démarrage et le ferme à l'arrêt.
Le test de démarrage s'exécute avec `python -m unittest discover -s mcp-server`.

Les outils prévus sont :

| Outil MCP | Fonction |
|---|---|
| get_health_status | Consulter l'état de santé |
| get_resources | Consulter les ressources |
| get_weather | Consulter la météo |
| get_alerts | Consulter les alertes |
| get_mission_status | Consulter la mission |
| get_risk_assessment | Consulter le niveau de risque |
| create_task | Créer une tâche autorisée |

Le serveur MCP ne doit pas contourner les règles métier du backend.

Les actions sensibles nécessitent une authentification, une validation des entrées et une confirmation adaptée.

## 11. Mode hors ligne et résilience

L'application est conçue comme une Progressive Web App.

Les données utiles à la consultation hors ligne sont conservées dans IndexedDB :
- Check-lists.
- Missions.
- Dernières mesures disponibles.

Le service worker permet de mettre en cache les ressources nécessaires à l'application.

En cas de perte de connexion :
- L'interface reste consultable avec les données mises en cache.
- Les données anciennes sont identifiées comme telles.
- Les données indisponibles ne sont jamais présentées comme des données normales.
- Les actions nécessitant le serveur sont signalées comme non disponibles.

Les simulateurs permettent de poursuivre les démonstrations sans matériel physique.

## 12. Sécurité

Les mesures de sécurité prévues comprennent :

- Gestion des rôles Explorer et Supervisor.
- Authentification et contrôle des autorisations.
- Validation des entrées avec Pydantic.
- Protection des endpoints sensibles.
- Gestion sécurisée des variables d'environnement.
- Contrôle des actions réalisées via MCP.
- Traçabilité des décisions de validation.
- Utilisation de connexions sécurisées en production.

## 13. Qualité logicielle et tests

Le projet adopte une démarche inspirée du Toyota Production System.

Les tests sont répartis en trois niveaux :

| Niveau | Outil | Objectif |
|---|---|---|
| Backend | Pytest | Tester les services et règles métier |
| Frontend | Vitest | Tester les composants et utilitaires |
| Application complète | Playwright | Tester les parcours utilisateur |

La chaîne d'intégration continue doit vérifier :
- L'installation des dépendances.
- L'exécution des tests.
- La génération des rapports de couverture.
- L'analyse de qualité SonarCloud.
- Les contrôles de sécurité et de dépendances.

Les fonctionnalités critiques doivent être couvertes par des tests automatisés.

## 14. Déploiement

Docker Compose permet de lancer les composants nécessaires dans un environnement reproductible.

Les services prévus sont :
- Frontend.
- Backend.
- Base de données.
- Serveur MCP.

Le package Litha Loader reste indépendant et peut être intégré au frontend ou à une autre application web.

## 15. Conclusion technique

Cette architecture sépare l'interface, la logique métier, le stockage et les intégrations externes.

Elle permet de développer NAMIB GUARD de manière modulaire, testable et évolutive, tout en conservant une priorité absolue : la sécurité de l'explorateur.

La distinction entre données normales, invalides et indisponibles constitue une règle fondamentale de l'ensemble du système.