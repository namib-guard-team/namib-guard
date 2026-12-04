
# NG-008 — Contrats API NAMIB GUARD

## 1. Objectif

Ce document définit les contrats de communication entre le frontend React, le backend FastAPI, les objets connectés simulés et le serveur MCP.

L'API permet de consulter les données de l'explorateur, de suivre les missions, de gérer les alertes et de transmettre des actions sécurisées.

## 2. Conventions générales

- Préfixe REST : `/api/v1`
- Format des échanges : JSON
- Encodage : UTF-8
- Dates : ISO 8601 au format UTC
- Authentification : Bearer Token
- Identifiants : entiers ou UUID selon le modèle SQLAlchemy retenu
- Documentation interactive : `/docs`
- Documentation OpenAPI : `/openapi.json`

### En-têtes HTTP

Requête authentifiée :

```http
Authorization: Bearer <access_token>
Content-Type: application/json
Accept: application/json
```

Les routes de lecture publiques ou de santé explicitement autorisées pourront fonctionner sans authentification.

## 3. Format standard des réponses

### Réponse réussie

Les données sont retournées directement au format JSON correspondant au schéma de chaque endpoint.

### Réponse d'erreur

```json
{
  "detail": "Description de l'erreur",
  "code": "RESOURCE_NOT_FOUND"
}
```

Les erreurs de validation FastAPI peuvent également contenir les détails des champs invalides.

## 4. Contrat principal du tableau de bord

### GET `/api/v1/dashboard`

Récupère les informations principales du cockpit de l'explorateur.

Authentification : Explorer ou Supervisor.

Réponse HTTP 200 :

```json
{
  "explorer_id": 1,
  "mission_day": 4,
  "health": {
    "heart_rate": 105,
    "body_temperature": 38.2,
    "activity": 65,
    "simulated": true
  },
  "environment": {
    "temperature": 42.5,
    "humidity": 18,
    "wind_speed": 24
  },
  "resources": {
    "water_percent": 65,
    "food_percent": 80,
    "energy_percent": 72
  },
  "position": {
    "latitude": -24.5,
    "longitude": 15.8
  },
  "risk": {
    "level": "high",
    "recommendation": "Suspendre le départ et se reposer",
    "simulated": true
  }
}
```

Les valeurs sont des exemples de démonstration et ne représentent pas des mesures réelles.

## 5. Contrats de santé et de surveillance

### GET `/api/v1/health`

Vérifie la disponibilité du backend.

Réponse HTTP 200 :

```json
{
  "status": "ok",
  "service": "namib-guard-api",
  "database": "connected"
}
```

### GET `/api/v1/health-status`

Récupère les dernières données physiologiques de l'explorateur.

Paramètres :
- `explorer_id` : identifiant de l'explorateur.

Réponse HTTP 200 :

```json
{
  "explorer_id": 1,
  "heart_rate": 105,
  "body_temperature": 38.2,
  "activity": 65,
  "recorded_at": "2026-12-04T01:30:00Z",
  "simulated": true,
  "validation_status": "normal"
}
```

Les données physiologiques doivent être identifiées comme simulées ou réelles.

## 6. Contrats des ressources et équipements

### GET `/api/v1/resources`

Récupère les ressources disponibles pour une mission.

Paramètres :
- `mission_id` : identifiant de la mission.

Réponse HTTP 200 :

```json
{
  "mission_id": 1,
  "resources": [
    {
      "id": 1,
      "name": "water",
      "quantity": 65,
      "unit": "percent",
      "threshold": 20,
      "status": "normal"
    },
    {
      "id": 2,
      "name": "energy",
      "quantity": 15,
      "unit": "percent",
      "threshold": 20,
      "status": "warning"
    }
  ]
}
```

### GET `/api/v1/equipment`

Récupère l'état des équipements de la mission.

Paramètres :
- `mission_id` : identifiant de la mission.

Réponse HTTP 200 :

```json
{
  "mission_id": 1,
  "equipment": [
    {
      "id": 1,
      "name": "QrX16",
      "battery_level": 85,
      "status": "operational"
    },
    {
      "id": 2,
      "name": "LifeBand",
      "battery_level": 92,
      "status": "operational"
    }
  ]
}
```

## 7. Contrats météorologiques et position

### GET `/api/v1/weather`

Récupère les conditions météorologiques.

Paramètres facultatifs :
- `latitude`
- `longitude`

Réponse HTTP 200 :

```json
{
  "temperature": 42.5,
  "humidity": 18,
  "wind_speed": 24,
  "source": "open-meteo",
  "recorded_at": "2026-12-04T01:30:00Z",
  "simulated": false,
  "availability_status": "available"
}
```

Si Open-Meteo est indisponible, le backend doit utiliser son mécanisme de repli lorsqu'une donnée de remplacement existe. Cette donnée doit être clairement identifiée comme simulée ou issue d'une source de repli.

### GET `/api/v1/position`

Récupère la dernière position connue de l'explorateur.

Paramètres :
- `explorer_id`

Réponse HTTP 200 :

```json
{
  "explorer_id": 1,
  "latitude": -24.5,
  "longitude": 15.8,
  "recorded_at": "2026-12-04T01:30:00Z",
  "availability_status": "available"
}
```

## 8. Contrats des alertes et des risques

### GET `/api/v1/alerts`

Récupère les alertes de la mission.

Paramètres facultatifs :
- `mission_id`
- `status`
- `severity`

Réponse HTTP 200 :

```json
{
  "alerts": [
    {
      "id": 1,
      "title": "Risque de coup de chaleur",
      "severity": "critical",
      "status": "active",
      "description": "Température corporelle élevée",
      "created_at": "2026-12-04T01:30:00Z"
    }
  ]
}
```

### PATCH `/api/v1/alerts/{alert_id}`

Permet au Supervisor d'acquitter ou de résoudre une alerte.

Authentification : Supervisor uniquement.

Corps de requête :

```json
{
  "status": "acknowledged"
}
```

Valeurs autorisées :
- `active`
- `acknowledged`
- `resolved`

Réponse HTTP 200 :

```json
{
  "id": 1,
  "status": "acknowledged",
  "updated": true
}
```

### GET `/api/v1/risk-assessment`

Récupère l'évaluation actuelle des risques.

Paramètres :
- `mission_id`

Réponse HTTP 200 :

```json
{
  "mission_id": 1,
  "level": "high",
  "recommendation": "Suspendre le départ",
  "assessed_at": "2026-12-04T01:30:00Z",
  "simulated": true
}
```

## 9. Contrats des missions et check-lists

### GET `/api/v1/missions`

Liste les missions accessibles à l'utilisateur authentifié.

Réponse HTTP 200 :

```json
{
  "missions": [
    {
      "id": 1,
      "name": "Exploration Namib",
      "status": "active",
      "start_date": "2026-12-04"
    }
  ]
}
```

### GET `/api/v1/missions/{mission_id}`

Récupère le détail d'une mission.

### GET `/api/v1/missions/{mission_id}/tasks`

Récupère les tâches d'une mission.

Réponse HTTP 200 :

```json
{
  "mission_id": 1,
  "tasks": [
    {
      "id": 1,
      "title": "Vérifier la réserve d'eau",
      "description": "Contrôler le niveau des réserves",
      "mandatory": true,
      "completed": false
    }
  ]
}
```

### POST `/api/v1/tasks`

Crée une tâche pour une mission.

Authentification : utilisateur autorisé.

Corps de requête :

```json
{
  "mission_id": 1,
  "title": "Contrôler les panneaux solaires",
  "description": "Vérifier le fonctionnement des panneaux",
  "mandatory": true
}
```

Réponse HTTP 201 :

```json
{
  "id": 2,
  "mission_id": 1,
  "title": "Contrôler les panneaux solaires",
  "mandatory": true,
  "completed": false
}
```

### PATCH `/api/v1/tasks/{task_id}`

Met à jour l'état d'une tâche.

Corps de requête :

```json
{
  "completed": true
}
```

Réponse HTTP 200 :

```json
{
  "id": 2,
  "completed": true
}
```

## 10. Contrats de validation des données

### GET `/api/v1/anomalies`

Récupère les anomalies détectées.

Réponse HTTP 200 :

```json
{
  "anomalies": [
    {
      "id": 1,
      "anomaly_type": "duplicate",
      "description": "Mesure reçue en double",
      "status": "pending"
    }
  ]
}
```

### POST `/api/v1/validation-decisions`

Enregistre la décision d'un utilisateur sur une anomalie.

Authentification : Supervisor.

Corps de requête :

```json
{
  "anomaly_id": 1,
  "decision": "accept",
  "reason": "La mesure corrigée est cohérente avec les données sources"
}
```

Valeurs autorisées :
- `accept`
- `reject`

Réponse HTTP 201 :

```json
{
  "id": 1,
  "anomaly_id": 1,
  "decision": "accept",
  "reason": "La mesure corrigée est cohérente avec les données sources",
  "decided_at": "2026-12-04T01:30:00Z"
}
```

Une décision doit être traçable et ne doit jamais effacer la mesure originale.

## 11. Contrat SOS

### POST `/api/v1/sos`

Déclenche une demande d'assistance urgente.

Authentification : Explorer.

Corps de requête :

```json
{
  "explorer_id": 1,
  "mission_id": 1,
  "latitude": -24.5,
  "longitude": 15.8,
  "message": "Assistance urgente nécessaire"
}
```

Réponse HTTP 201 :

```json
{
  "alert_id": 12,
  "status": "active",
  "severity": "critical",
  "message": "Demande SOS transmise au centre de supervision"
}
```

Une demande SOS doit être enregistrée durablement avant de confirmer sa création.

## 12. Contrats WebSocket

Les WebSockets permettent de transmettre les événements en temps réel sans recharger le cockpit.

### `/ws/monitoring`

Flux de surveillance des mesures physiologiques, environnementales et des ressources.

Exemple de message :

```json
{
  "type": "monitoring_update",
  "timestamp": "2026-12-04T01:30:00Z",
  "data": {
    "heart_rate": 105,
    "body_temperature": 38.2,
    "water_percent": 65,
    "temperature": 42.5
  }
}
```

### `/ws/alerts`

Flux des nouvelles alertes et des changements de statut.

Exemple de message :

```json
{
  "type": "new_alert",
  "data": {
    "id": 12,
    "title": "Détection de serpent",
    "severity": "critical",
    "status": "active",
    "source": "CH2019"
  }
}
```

### Gestion des déconnexions

- Le frontend détecte une déconnexion.
- Il tente une reconnexion avec temporisation progressive.
- Il conserve le dernier état connu avec son horodatage.
- Il affiche clairement que les données ne sont plus actualisées.
- Une absence de message ne signifie jamais une absence de danger.

## 13. Codes HTTP et erreurs

| Code | Signification |
|---|---|
| 200 | Requête réussie |
| 201 | Ressource créée |
| 204 | Opération réussie sans contenu |
| 400 | Requête invalide |
| 401 | Authentification nécessaire |
| 403 | Permission insuffisante |
| 404 | Ressource introuvable |
| 409 | Conflit de données |
| 422 | Erreur de validation |
| 429 | Trop de requêtes |
| 500 | Erreur interne |
| 503 | Service indisponible |

## 14. Sécurité et permissions

| Fonctionnalité | Explorer | Supervisor |
|---|---|---|
| Consulter le cockpit | Oui | Oui |
| Consulter les mesures | Oui | Oui |
| Consulter les ressources | Oui | Oui |
| Consulter les missions | Oui | Oui |
| Mettre à jour ses tâches | Oui | Selon permission |
| Déclencher un SOS | Oui | Non |
| Consulter les alertes | Oui | Oui |
| Acquitter une alerte | Non | Oui |
| Résoudre une alerte | Non | Oui |
| Valider une anomalie | Non | Oui |

Les règles suivantes s'appliquent :
- Vérification des rôles côté backend.
- Validation de toutes les entrées avec Pydantic.
- Protection des routes sensibles.
- Limitation des requêtes sur les actions sensibles.
- Journalisation des actions importantes.
- Aucun secret dans le code source.
- Confirmation explicite avant les actions sensibles déclenchées par MCP.

## 15. Règle critique sur les données

Le backend doit distinguer trois états :

| État | Définition | Comportement |
|---|---|---|
| normal | Mesure disponible et valide | Exploitation autorisée |
| invalid | Mesure reçue mais incohérente | Exclusion ou contrôle |
| unavailable | Mesure absente ou inaccessible | Danger non écarté |

Une donnée indisponible ne doit jamais être convertie en zéro ou considérée comme normale.

Les réponses doivent conserver les informations permettant d'identifier la source, la date et la validité des mesures.

## 16. Intégration MCP

Le serveur MCP consomme les endpoints REST réels du backend.

Outils de lecture disponibles :

| Outil MCP | Endpoint backend |
|---|---|
| get_health_status | GET `/api/v1/health-status` |
| get_resources | GET `/api/v1/resources` |
| get_weather | GET `/api/v1/weather` |
| get_alerts | GET `/api/v1/alerts` |
| get_mission_status | GET `/api/v1/missions/{mission_id}` |
| get_risk_assessment | GET `/api/v1/risk-assessment` |

Les outils renvoient le JSON du backend, y compris les valeurs manquantes
et les indicateurs de simulation. Une requête en échec produit une erreur MCP.

L'outil `create_task` appelle `POST /api/v1/tasks` avec le jeton
`NG_API_TOKEN`. Il vérifie l'identifiant de mission, le titre et la check-list,
puis demande à l'utilisateur de confirmer la tâche proposée dans le client MCP.
Le client doit prendre en charge les demandes de confirmation MCP (elicitation).
Un refus, une annulation ou un client incompatible empêche l'envoi du POST.
L'API applique ensuite les permissions du compte associé au jeton.

Les outils MCP doivent respecter les mêmes règles d'authentification, de validation et d'autorisation que le frontend.

## 17. Tests de conformité API prévus

Les contrats devront être vérifiés lors de l'implémentation avec Pytest et FastAPI TestClient.

Cas à couvrir :

1. Le tableau de bord retourne les champs attendus.
2. Une mission inexistante retourne 404.
3. Une requête non authentifiée vers une route protégée retourne 401.
4. Un Explorer ne peut pas acquitter une alerte.
5. Un Supervisor autorisé peut acquitter une alerte.
6. Une tâche invalide retourne 422.
7. Une anomalie conserve les données sources.
8. Une donnée indisponible reste identifiée comme indisponible.
9. Une demande SOS crée une alerte critique.
10. Les WebSockets transmettent les événements attendus.

## 18. État de validation

- [x] Préfixe API `/api/v1` défini.
- [x] Format JSON défini.
- [x] Contrat du dashboard documenté.
- [x] Contrats de santé et ressources documentés.
- [x] Contrats météo et position documentés.
- [x] Contrats alertes et risques documentés.
- [x] Contrats missions et tâches documentés.
- [x] Contrats de validation documentés.
- [x] Contrat SOS documenté.
- [x] WebSockets documentés.
- [x] Permissions et sécurité définies.
- [x] Intégration MCP documentée.

**Important :** ce document décrit les contrats cibles. Les endpoints ne sont considérés comme implémentés qu'après leur création et leur validation par les tests backend.
