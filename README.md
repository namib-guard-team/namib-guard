# NAMIB GUARD

NAMIB GUARD est un projet d’application web pour la Nuit de l’Info 2026. Il vise à aider un explorateur du désert du Namib à préparer ses sorties, suivre son état et ses ressources, et demander de l’aide. Un superviseur au QG doit pouvoir suivre la mission à distance et prendre en charge les alertes.

## État du dépôt

Le cockpit React, l’API FastAPI, les simulateurs et le serveur MCP sont intégrés. Le composant Litha dispose de son propre paquet npm dans le dépôt.

## Périmètre du MVP proposé

- **Explorateur** — Consulter un tableau de bord adapté au smartphone qui rassemble l’état de santé, la position, la météo, les ressources et les équipements. Préparer ses sorties à l’aide de listes de vérification, recevoir les alertes et déclencher un SOS.
- **Superviseur au QG** — Consulter l’état de la mission et acquitter les alertes.
- **Démonstration** — Utiliser des objets connectés simulés et identifier leurs mesures dans l’interface. Distinguer une mesure valide, une mesure invalide et une mesure indisponible. Une mesure critique invalide ou indisponible doit être signalée et ne doit jamais conduire à un niveau de risque faible par défaut.

Le périmètre reste à valider dans le [ticket NG-003](https://github.com/namib-guard-team/namib-guard/issues/1). La [PWA](https://github.com/namib-guard-team/namib-guard/issues/43) est également prévue pour consulter hors ligne les listes de vérification et les dernières mesures disponibles, avec indication de leur fraîcheur.

## Défis prévus

Les intitulés ci-dessous décrivent les axes de travail du projet. Les intitulés officiels restent à confirmer.

| Axe | Résultat visé |
| --- | --- |
| [Sujet principal — Assistance à l’explorateur](https://github.com/namib-guard-team/namib-guard/issues/66) | Suivre la mission et gérer les alertes à partir de mesures, dont celles des objets connectés simulés. |
| [Data Detective](https://github.com/namib-guard-team/namib-guard/issues/23) | Montrer les sources et les anomalies, comparer les valeurs avant et après correction, et tracer la décision de l’utilisateur. |
| [Toyota TPS et SonarCloud](https://github.com/namib-guard-team/namib-guard/issues/9) | Mettre en place le flux de contribution et les contrôles de qualité. |
| [Intégration MCP](https://github.com/namib-guard-team/namib-guard/issues/60) | Donner à un assistant IA accès aux informations et aux actions autorisées. |
| [Litha Loader](https://github.com/namib-guard-team/namib-guard/issues/61) | Fournir une animation de chargement accessible, avec un indicateur de progression et une option de réduction des animations. |

## Installation locale

Lance `docker compose up --build -d`, puis ouvre [le cockpit local](http://localhost:8080)
ou [la documentation de l’API](http://localhost:8080/docs). Les données de mission sont
conservées dans le volume Docker `mission-data`.

## Parcours du jury

Les captures proviennent du conteneur de démonstration avec les données simulées.
Ouvre le [cockpit](docs/jury/cockpit.png), utilise **Simuler un dépassement**, puis
observe les mesures et alertes. Dans [Data Detective](docs/jury/detective.png),
clique sur **Analyser le jeu simulé** pour comparer les relevés. Accède ensuite
à [Supervision QG](docs/jury/qg.png) avec le compte de démonstration pour
consulter les alertes. Dans Missions, ouvre une check-list avant de passer
hors connexion pour vérifier la consultation de la dernière copie.

- **Exploration** — ouvre le cockpit et consulte les mesures et les alertes simulées.
- **Data Detective** — dans la documentation interactive de l’API, utilise
  `POST /api/v1/data-detective/run` pour consulter les anomalies et les relevés corrigés.
- **Toyota** — consulte le [classement](https://haingue.github.io/nuitdelinfo2026/) et les
  [rapports de tests GitHub](https://github.com/namib-guard-team/namib-guard/actions/workflows/tests.yml).
- **MCP** — suis le [guide de démarrage](docs/04-architecture.md) pour lancer les outils de lecture et de création de tâche.
- **Litha** — consulte le [paquet et les instructions de démonstration](packages/litha-loader/README.md).

Après les tests, GitHub Actions construit l’image Docker et interroge le cockpit et
l’API. Un push validé sur `main` publie l’image dans GHCR, avec le SHA du commit
comme étiquette. Pour un hébergement public, configure les jetons hors du dépôt,
désactive les jetons de démonstration avec `NG_DEMO_MODE=false`, monte un volume
sur `/data` et expose le port 8000 derrière HTTPS.


## Dépôts et suivi

- [Dépôt GitHub](https://github.com/namib-guard-team/namib-guard) et [tickets du projet](https://github.com/namib-guard-team/namib-guard/issues)
- [Dépôt GitLab ESIEA](https://gitlab.esiea.fr/sunny/nuit_info)
