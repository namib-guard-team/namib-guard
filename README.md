# NAMIB GUARD

NAMIB GUARD est un projet d’application web pour la Nuit de l’Info 2026. Il vise à aider un explorateur du désert du Namib à préparer ses sorties, suivre son état et ses ressources, et demander de l’aide. Un superviseur au QG doit pouvoir suivre la mission à distance et prendre en charge les alertes.

## État du dépôt

Cette branche contient la documentation d’accueil du projet. Aucune fonctionnalité applicative n’y est implémentée à ce stade. Le frontend, l’API, les simulateurs d’objets connectés, le serveur MCP, le composant Litha et la configuration d’intégration continue sont prévus.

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

L’installation et le démarrage de l’application restent à documenter et à vérifier lorsque les modules et leurs fichiers de configuration seront disponibles dans cette branche.

## Dépôts et suivi

- [Dépôt GitHub](https://github.com/namib-guard-team/namib-guard) et [tickets du projet](https://github.com/namib-guard-team/namib-guard/issues)
- [Dépôt GitLab ESIEA](https://gitlab.esiea.fr/sunny/nuit_info)
