# NAMIB GUARD — Conception UI/UX

[Ticket NG-005](https://github.com/namib-guard-team/namib-guard/issues/5) · Proposition à valider avec l’équipe. L’image officielle reste la référence visuelle de l’équipe. Faute d’accès à la pièce jointe lors de la rédaction, les schémas ci-dessous interprètent la direction artistique écrite. Leur fidélité à l’image reste à vérifier.

Le socle React et TypeScript existe dans le dépôt. Les écrans, composants et comportements décrits ici constituent la conception cible. Ils s’appuient sur les [besoins fonctionnels](02-besoins-fonctionnels.md), l’[architecture](04-architecture.md) et les [contrats API](06-api-contracts.md).

## Charte graphique

L’ambiance de cockpit d’expédition repose sur un cadre anthracite, des panneaux sable et ivoire et des commandes orange. La carte et les équipements donnent le contexte de la mission. Les alertes et les actions urgentes restent les éléments les plus visibles, y compris lorsque toutes les rubriques sont affichées.

| Couleur | Valeur | Usage |
| --- | --- | --- |
| Anthracite | `#282828` | Barre de navigation, cadre du cockpit, texte principal sur fond clair |
| Sable clair | `#FAE8D0` | Fond des zones de travail |
| Ivoire | `#FFF5E7` | Cartes de mesures et texte sur les zones sombres |
| Orange désert | `#F59E32` | Action principale et sélection active, avec texte anthracite |
| Terre cuite | `#B85C38` | Accent graphique et repères sur fond clair |
| Rouge danger | `#C62828` | Alerte critique et SOS, avec libellé et pictogramme |
| Vert opérationnel | `#27834B` | Pictogramme d’état opérationnel accompagné d’un libellé |
| Bleu eau | `#258DD2` | Jauge d’eau avec valeur et libellé anthracite sur ivoire |

- **Barlow** pour les titres et les chiffres mis en avant. **Inter** pour les commandes, les unités et le texte courant. Utiliser des chiffres tabulaires pour limiter les mouvements de mise en page lors des actualisations.
- Proposer une grille d’espacement de 4, 8, 12, 16, 24 et 32 px. Présenter chaque mesure avec son nom, sa valeur et son unité regroupées, puis sa source et sa fraîcheur.
- Construire les panneaux, la navigation et les commandes en HTML et CSS. Les visuels du Namib et des équipements restent des illustrations ponctuelles. Utiliser des créations originales ou des ressources dont la licence autorise l’usage prévu. Conserver source, auteur, licence et attribution requise. Afficher l’attribution des données et des tuiles dans la carte.

## Cockpit de l’explorateur

### Ordinateur

```text
┌──────────────────────────────────────────────────────────────┐
│ NAMIB GUARD · Mission active    Connexion · Dernier relevé   │
├──────────────┬───────────────────────────────────────────────┤
│ Navigation   │ Alerte prioritaire                    [SOS]  │
│              ├─────────────┬────────────────┬────────────────┤
│ Cockpit      │ LifeBand    │ Carte Leaflet  │ Ressources     │
│ Missions     │ Mesures     │ Position datée │ Eau · Vivres   │
│ Carte        │ Tendances   │ Météo          │ Énergie        │
│ Alertes      │             │                │ QrX16 · CH2019 │
│              ├─────────────┴────────────────┴────────────────┤
│              │ Mission active · Prochaine tâche obligatoire │
└──────────────┴───────────────────────────────────────────────┘
```

Le bandeau d’urgence précède les autres données dans l’ordre de lecture. En l’absence d’alerte active, l’interface peut afficher « Aucune alerte reçue » seulement si le flux et le périmètre de consultation sont connus. Un flux interrompu doit rendre visible le risque non évalué. Afficher les dernières mesures disponibles dans leurs cartes et une tendance Recharts avec résumé textuel dans le détail LifeBand.

### Mobile et tablette

```text
Mission active · État de connexion
Alerte prioritaire           [SOS]
LifeBand · Dernier relevé
Eau · Vivres · Énergie
QrX16 · CH2019
Position et météo · Ouvrir la carte
Prochaine tâche obligatoire
Cockpit | Missions | Carte | Alertes
```

Sur téléphone, utiliser une colonne. La synthèse de la carte ouvre la vue Leaflet dédiée. La barre d’urgence reste accessible lors du défilement sans masquer le contenu ou le focus. Tenir compte des marges de sécurité de l’écran. Sur une largeur intermédiaire, passer à deux colonnes lorsque le contenu tient et compacter la navigation. Les actions principales restent utilisables au pouce, avec des cibles visées d’au moins 44 × 44 px.

## Supervision QG

```text
Mission autorisée ▾ · Connexion · Dernière réception
File d’alertes             | Détail de l’alerte sélectionnée
Gravité, source, heure     | Mesures et position datées
État et filtres            | [Acquitter] [Résoudre]
───────────────────────────┴────────────────────────────────
Anomalies · Valeur d’origine · Proposition · Décision motivée
```

Placer les alertes critiques actives en tête de file, puis trier les alertes de même priorité par date. Sur écran étroit, le détail suit la liste et un retour replace le focus sur l’alerte sélectionnée. L’acquittement et la résolution sont des actions distinctes. Mettre à jour leur état après confirmation API et annoncer le résultat. La vue Data Detective présente source, valeur originale et proposition, puis permet au superviseur autorisé d’enregistrer un choix motivé.

## Composants et intégration

| Composants prévus | Responsabilité |
| --- | --- |
| Cadre d’application, navigation, bandeau de connexion | Partager les repères entre les écrans, indiquer la mission active et l’état du flux |
| Barre d’urgence, bouton SOS, liste et détail d’alerte | Rendre visibles la gravité, la provenance et le résultat des actions |
| Carte de mesure, indicateur d’état, jauge de ressource | Afficher valeur, unité, fraîcheur et badges de provenance indépendants |
| Carte LifeBand, tendance Recharts | Montrer mesures et historique disponible, avec résumé et données textuelles accessibles |
| Carte Leaflet et résumé de position | Afficher position datée et attribution, avec coordonnées et commandes utilisables au clavier |
| Carte équipement, vue météo, liste de vérification | Exposer l’état de QrX16 et CH2019, la provenance météo et l’avancement des tâches |
| Comparateur d’anomalie, formulaire de décision | Montrer les deux valeurs et conserver le motif lors d’un échec d’enregistrement |
| Panneau d’état, chargeur Litha | Présenter indisponibilité, erreur ou chargement. Prévoir un retour statique avec réduction des animations |

Construire des composants React indépendants et typés. Centraliser l’adaptation des réponses dans la couche d’accès aux données TypeScript. Les écrans combinent le résumé `/api/v1/dashboard` avec les contrats spécialisés pour la santé, la météo, la position, les ressources, les équipements, les missions, les alertes et les anomalies. Utiliser `/ws/monitoring` et `/ws/alerts` pour les mises à jour prévues et afficher la dernière réception lors d’une coupure. Le serveur reste l’autorité pour les permissions, le niveau de risque et les écritures. L’interface applique les états fournis et signale les valeurs absentes.

## Navigation et parcours

1. **Préparer une sortie.** Cockpit → Missions → liste de vérification → carte et météo. Indiquer les tâches obligatoires restantes et confirmer les mises à jour enregistrées.
2. **Suivre son état.** Cockpit → LifeBand ou ressources → détail daté. Permettre l’accès direct aux alertes depuis le bandeau.
3. **Demander de l’aide.** SOS → envoi en cours → confirmation serveur ou « Envoi non confirmé ». Empêcher le double déclenchement pendant la requête. Si l’état final est incertain, préserver cette information à l’écran. Le QG voit ensuite l’alerte persistée et peut l’acquitter.
4. **Prendre en charge une anomalie.** QG → Anomalies → comparaison des valeurs → décision motivée. Le succès de l’écriture ramène au détail de la décision.
5. **Continuer hors connexion.** Depuis le cockpit ou la mission, consulter les données réellement mises en cache lorsque la PWA est disponible. La déconnexion et l’âge du relevé restent visibles au retour vers une autre rubrique.

## États et provenance

| État | Affichage et comportement |
| --- | --- |
| Normal | Mesure valide avec unité, horodatage et source. La validité technique ne détermine pas la gravité. |
| Critique | Pictogramme, libellé explicite et traitement rouge. Afficher la source et la gravité renvoyée par le serveur. |
| Invalide | Libellé « Mesure invalide ». Indiquer « Danger non écarté » si la mesure est critique pour l’évaluation. |
| Indisponible | Libellé « Indisponible ». Si une valeur ancienne exploitable est conservée, la présenter comme dernier relevé connu avec son heure. |
| Chargement | Libellé « Chargement » et progression si elle est connue. Garder les alertes et actions d’urgence indépendantes d’un panneau secondaire en chargement. |
| Erreur | Indiquer ce qui a échoué et proposer de réessayer une lecture lorsque c’est possible. Une écriture sans confirmation reste signalée comme non confirmée. |
| Hors connexion | Bandeau persistant, heure de dernière réception et mention « Non actualisé » sur les données concernées. Signaler les actions nécessitant le serveur comme indisponibles. |

Afficher la mention **« Simulé »** à côté de la donnée dès que sa provenance le signale, y compris dans les détails, graphiques et alertes associés. Un scénario de démonstration porte aussi une mention globale. Conserver ces indications dans le cache. Une provenance inconnue reste « Source non confirmée ». Une météo de repli porte son propre libellé. Les maquettes et jeux de tests à valeurs fictives portent la mention « Données simulées ». Ne déduire aucun diagnostic ni niveau de sécurité côté interface. Une donnée invalide ou indisponible ne signifie jamais une absence de danger.

## Accessibilité WCAG 2.2 AA

Appliquer les critères de contraste du texte et des éléments interactifs, de navigation au clavier, de visibilité et de non-masquage du focus, de réorganisation du contenu, de taille des cibles et d’annonce des changements d’état. Les éléments nécessaires pour comprendre la carte et les graphiques disposent d’un équivalent textuel. [Recommandation WCAG 2.2 du W3C](https://www.w3.org/TR/WCAG22/)

| Paire opaque | Rapport calculé | Usage |
| --- | ---: | --- |
| Anthracite / ivoire | 13,67:1 | Texte et commandes |
| Anthracite / sable | 12,30:1 | Texte et commandes |
| Anthracite / orange | 6,89:1 | Libellé des actions orange |
| Ivoire / rouge danger | 5,21:1 | Texte du SOS et des alertes critiques |
| Terre cuite / ivoire | 4,21:1 | Repère graphique avec libellé anthracite |
| Vert opérationnel / ivoire | 4,39:1 | Pictogramme avec libellé anthracite |
| Bleu eau / ivoire | 3,35:1 | Jauge avec libellé anthracite |
| Orange / ivoire | 1,98:1 | Ajouter une bordure contrastée si elle est nécessaire pour identifier la commande |

- Vérifier au minimum 4,5:1 pour le texte courant et 3:1 pour le grand texte et les éléments graphiques ou contours nécessaires. Refaire la mesure sur les états survol, focus et sélection, ainsi que sur les fonds réellement rendus.
- Vérifier le zoom texte à 200 % et la réorganisation à 320 px CSS sans défilement horizontal du tableau de bord. La carte peut conserver son interaction bidimensionnelle. Les commandes et le résumé de position restent accessibles hors de la carte.
- Prévoir des cibles d’au moins 24 × 24 px CSS en conception, avec la cible ergonomique supérieure pour les actions principales. Tester les parcours au clavier, le retour de focus des dialogues et la lecture d’écran. Annoncer les nouvelles alertes prioritaires et les confirmations sans lire chaque mise à jour des capteurs.

## Tests, Toyota TPS et SonarCloud

| Niveau prévu | Scénarios à vérifier |
| --- | --- |
| Vitest et Testing Library | Rechercher les éléments par rôle et nom accessible, puis agir comme l’utilisateur. Vérifier la provenance simulée, la donnée invalide ou absente, la fraîcheur, le changement de gravité, le chargement partiel et les retours du SOS et du QG. |
| Intégration React | Rejouer les contrats REST et WebSocket avec des réponses de test explicites. Vérifier les coupures, les erreurs, les contrôles de rôle, l’absence de confirmation prématurée et le retour du focus. Vérifier le résumé accessible des cartes et graphiques. |
| Playwright | Parcourir le cockpit mobile et ordinateur, préparer une sortie, déclencher un SOS, acquitter l’alerte au QG et rejeter une décision non autorisée. Couvrir coupure et reconnexion, puis cache chaud et cache vide lorsque la PWA sera intégrée. |
| Revue manuelle | Vérifier les contrastes réels, la lisibilité à petite largeur, le clavier, un lecteur d’écran et la réduction des animations. Consigner les écarts avec le scénario et le ticket associé. |

Le socle actuel utilise Vitest avec V8. Lors de l’implémentation, ajouter les tests comportementaux avec Testing Library et les parcours Playwright. Exécuter `npm run test:coverage` et `npm run build` dans le frontend. Vérifier la génération du LCOV et son import effectif dans l’analyse. Viser **au moins 80 % de couverture sur le nouveau code pertinent**, en traitant en priorité les branches liées au SOS, aux autorisations et aux données dégradées. Conserver les règles et le périmètre SonarCloud. Ajouter les tests au changement, rendre les écarts visibles en revue et relancer les mêmes scénarios après correction. [Configuration et rapports CI](07-tests-ci.md)

### Métrique communiquée de 16 %

Le **16 %** est une valeur communiquée par l’équipe dont le libellé, la branche et le périmètre restent **non confirmés**. Pour le commit `bcff034` sur `develop`, l’exécution GitHub Actions consultée publie deux rapports de couverture. Son journal Vitest affiche 20 % de lignes et 0 % de branches sur son périmètre frontend, et le journal Pytest affiche un total de 91 % sur son périmètre backend. Ces chiffres proviennent des outils de test et n’identifient pas la mesure SonarCloud. [Exécution GitHub Actions](https://github.com/namib-guard-team/namib-guard/actions/runs/47264514098)

Le rapport SonarCloud correspondant n’a pas pu être consulté. Pour attribuer le 16 %, relever dans l’analyse ou son export le nom exact de la mesure, le projet, la branche ou la demande de fusion, le commit, la date et le périmètre analysé. Si la mesure est une couverture, préciser si elle porte sur le nouveau code ou l’ensemble du code, puis vérifier quels rapports de tests ont été importés.
