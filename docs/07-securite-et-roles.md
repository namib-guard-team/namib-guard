# NG-048 : Vérification de la sécurité et des rôles

**Projet :** NAMIB GUARD, Nuit de l'Info 2026
**Issue :** NG-048
**Branche vérifiée :** `feat/namib-guard-mvp`

## 1. Objectif

Vérifier que le backend applique bien les règles de sécurité du contrat d'API (NG-008) : authentification, séparation des rôles Explorer et Supervisor, validation des entrées et protection des actions sensibles.

## 2. Authentification

- Toutes les routes métier exigent un en-tête `Authorization: Bearer <jeton>`. Sans jeton, ou avec un jeton inconnu, l'API répond **401**.
- Seule la route `GET /api/v1/health` est publique, pour la supervision technique.
- La comparaison des jetons se fait en temps constant (`secrets.compare_digest`), pour éviter de deviner un jeton caractère par caractère.
- Les jetons de démonstration (`explorer-demo-token`, `supervisor-demo-token`) ne sont actifs que si `NG_DEMO_MODE=true`. En dehors de la démonstration, on désactive ce mode et on définit `NG_EXPLORER_TOKEN` et `NG_SUPERVISOR_TOKEN` dans le fichier `.env`, qui n'est jamais commité.
- Les WebSockets `/ws/monitoring` et `/ws/alerts` refusent la connexion sans jeton valide (code 1008).

## 3. Matrice des permissions vérifiée

| Action | Route | Explorer | Supervisor |
|---|---|---|---|
| Consulter cockpit, mesures, ressources, missions, alertes | `GET` | Oui | Oui |
| Créer ou cocher une tâche | `POST /tasks`, `PATCH /tasks/{id}` | Oui | Oui |
| Déclencher un SOS | `POST /sos` | Oui | **Non (403)** |
| Acquitter une alerte | `PATCH /alerts/{id}` | **Non (403)** | Oui |
| Résoudre une alerte (justification obligatoire) | `PATCH /alerts/{id}` | **Non (403)** | Oui |
| Valider une anomalie | `POST /validation-decisions` | **Non (403)** | Oui |

Les rôles sont contrôlés côté backend, dans `backend/app/core/security.py` (`explorer_only`, `supervisor_only`, `any_user`). Le frontend ne peut pas contourner ces règles.

## 4. Protection des actions sensibles

- **SOS** : limité à 3 demandes par minute et par utilisateur. Au delà, l'API répond **429**. Le SOS est enregistré en base avant que la confirmation soit renvoyée, et la réponse précise qu'il s'agit d'une démonstration.
- **Résolution d'alerte** : refusée (**422**) sans justification d'au moins 5 caractères. Une alerte déjà résolue ne peut plus être modifiée (**409**).
- **Décisions Data Detective** : chaque décision est tracée (`ValidationDecision`) et la valeur d'origine n'est jamais effacée.
- **Journal** : les actions importantes (SOS, alertes, tâches, décisions, commandes du robot) sont enregistrées dans `mission_events` avec leur auteur.

## 5. Validation des entrées

Toutes les entrées passent par des schémas Pydantic (`backend/app/schemas/__init__.py`) :

- titres de tâches entre 3 et 200 caractères, liste de vérification limitée à `scientific`, `technical` ou `exit` ;
- identifiants strictement positifs, types vérifiés (une chaîne comme `"1; DROP TABLE tasks"` est rejetée) ;
- coordonnées GPS du SOS bornées (latitude entre -90 et 90, longitude entre -180 et 180) ;
- statuts et décisions limités à des valeurs connues.

Les requêtes SQL passent par SQLAlchemy avec des paramètres liés : aucune requête n'est construite par concaténation de texte.

## 6. Données et honnêteté de l'affichage

- Une donnée manquante n'est jamais remplacée par une valeur rassurante (tests du `DecisionEngine`).
- Toutes les données simulées portent `simulated: true`.
- Si Open-Meteo est injoignable, l'API le dit (`real_status: "unavailable"`) au lieu d'inventer une météo.

## 7. Tests associés

Fichier `backend/tests/test_security.py` (54 cas), plus les tests de rôles de `test_api.py`.

```
cd backend
python -m pytest -q
```

Résultat obtenu lors de la vérification : **89 tests réussis sur 89**.

## 8. Limites connues

- Les jetons sont statiques : il n'y a pas d'expiration ni de comptes utilisateurs réels. C'est acceptable pour la démonstration, mais il faudrait passer à des jetons signés (JWT) avec expiration pour un usage réel.
- La limitation du SOS est gardée en mémoire : elle se réinitialise au redémarrage du serveur.
- Les routes de simulation (`/simulation/*`) sont ouvertes aux deux rôles pour faciliter la démonstration. Il faudra les désactiver hors démonstration.
- Le CORS autorise uniquement les adresses locales du frontend (variable `NG_CORS_ORIGINS`).
