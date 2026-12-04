# NAMIB GUARD — Besoins fonctionnels

Document de conception pour le [ticket NG-004](https://github.com/namib-guard-team/namib-guard/issues/4). Le périmètre du MVP reste à valider avec l’équipe. Les critères décrivent des résultats attendus. La branche contient déjà une route de santé technique de l’API et une configuration du workflow Toyota TPS. Leur présence ne valide aucun parcours métier ni l’exécution du contrôle qualité.

## 1. Contexte et problématique

Pour la Nuit de l’Info 2026, NAMIB GUARD vise à assister un explorateur qui mène des missions scientifiques dans le désert du Namib. La chaleur, la fatigue extrême et les coupures réseau compliquent la lecture des mesures et la prise de décision. Le cockpit doit rendre immédiatement visibles les alertes, l’état des ressources et la fiabilité des données. Le QG doit pouvoir suivre la mission et prendre en charge les alertes reçues.

Le périmètre s’appuie sur le [README](../README.md), l’[architecture cible](04-architecture.md) et les [contrats API](06-api-contracts.md). Les contrats API font référence pour les formats, les routes et les permissions.

## 2. Acteurs

| Acteur | Besoin et responsabilité |
| --- | --- |
| Explorateur | Consulter le cockpit sur smartphone, vérifier son état et ses ressources, préparer ses sorties, lire les alertes et déclencher un SOS. |
| Superviseur QG | Consulter les missions autorisées, suivre les mesures, acquitter ou résoudre les alertes et décider du traitement des anomalies. |
| Objets connectés | Fournir des mesures ou des événements. LifeBand suit les paramètres physiologiques et l’activité. QrX16 est un robot d’assistance au déplacement. CH2019 surveille le périmètre, notamment pour détecter les serpents. La démonstration prévoit des sources simulées identifiées. |
| Assistant IA | Consulter les données autorisées via MCP et créer une tâche lorsque les permissions et la confirmation le permettent. |

## 3. Besoins fonctionnels et critères d’acceptation

### BF-01 — Cockpit numérique portable

- Sur un smartphone, l’explorateur voit les alertes actives et accède au SOS depuis le cockpit. Les rubriques santé, ressources, équipements, météo et position sont accessibles depuis ce même écran.
- Si certaines mesures manquent, les rubriques disponibles restent consultables et les autres affichent leur état d’indisponibilité.

### BF-02 — Surveillance physiologique avec LifeBand

- Lors d’un scénario simulé, les nouvelles mesures de fréquence cardiaque, de température corporelle et d’activité apparaissent dans le cockpit avec leur horodatage et la mention « Simulé ».
- Si le flux s’interrompt, la dernière mesure connue est datée et signalée comme non actualisée. En l’absence de mesure exploitable, l’état est affiché comme indisponible.

### BF-03 — Ressources vitales

- Le cockpit affiche les niveaux d’eau, de vivres et d’énergie. Un niveau qui franchit son seuil critique est identifié par un libellé visible sans dépendre de la couleur.
- Une ressource sans mesure exploitable affiche un état explicite. Une valeur de zéro n’est affichée que si elle a été effectivement mesurée et validée.

### BF-04 — Équipements QrX16 et CH2019

- L’explorateur peut identifier QrX16 et CH2019, consulter leur dernier état et lire le niveau de batterie lorsqu’il est disponible.
- Un événement périmétrique simulé provenant de CH2019 produit une alerte identifiable par sa source et sa provenance simulée. La perte du signal est visible dans l’état de l’équipement.

### BF-05 — Alertes et SOS

- Pour une alerte reçue, l’interface affiche le niveau de gravité, la source et l’heure. Les scénarios de chaleur, d’immobilité, d’alerte périmétrique et d’anomalie peuvent être vérifiés avec des données simulées.
- Un SOS émis par un explorateur autorisé crée une alerte critique persistante. L’interface confirme l’envoi après confirmation de l’enregistrement par le serveur. En cas d’échec ou d’absence de confirmation, elle indique que l’envoi n’est pas confirmé.

### BF-06 — Missions scientifiques et listes de vérification

- L’explorateur peut retrouver sa mission, consulter les étapes de préparation et identifier les tâches obligatoires restant à accomplir.
- Une tâche autorisée marquée comme terminée reste terminée après rechargement une fois l’enregistrement confirmé. Si l’enregistrement échoue, l’interface signale l’échec.

### BF-07 — Météo et cartographie

- La carte présente la dernière position valide disponible avec son heure de relevé. La météo indique sa source, son heure et, le cas échéant, son origine simulée ou de repli.
- Si Open-Meteo est indisponible, une donnée de repli est utilisée lorsqu’elle existe et son origine est affichée. En son absence, l’indisponibilité de la météo est explicite.

### BF-08 — Supervision QG

- Le superviseur consulte les mesures, les missions et les alertes autorisées. Le QG voit le SOS comme une alerte critique et peut l’acquitter.
- L’état enregistré reste visible après rechargement. Une tentative d’acquittement ou de résolution par un explorateur est refusée par le serveur.

### BF-09 — Validation et traçabilité des données

- Des cas de test distincts vérifient la détection d’un doublon, d’une valeur aberrante et d’une mesure absente. La source et l’état de la donnée sont identifiables.
- Lorsqu’une correction est proposée, le superviseur voit la valeur originale et la proposition, puis peut accepter ou rejeter la correction avec un motif. La décision et son horodatage sont consultables après rechargement. La mesure originale reste conservée.

### BF-10 — Interopérabilité MCP

- Les outils de lecture restituent les données renvoyées par l’API, avec leur provenance et leurs états de disponibilité lorsque le contrat les fournit. En cas d’erreur, l’outil signale l’échec.
- La création d’une tâche via `create_task` exige des entrées valides, une autorisation et une confirmation explicite. Si l’une de ces conditions manque, aucune tâche n’est créée.

### BF-11 — Bibliothèque de chargement Litha

- Le composant autonome représente une machine à café, indique le chargement et affiche la progression lorsqu’elle est connue. Son intégration le retire dès la fin du chargement ou affiche le résultat d’échec correspondant.
- Avec la préférence de réduction des animations activée, l’information de chargement reste lisible et accessible sans animation.

### BF-12 — Consultation hors connexion

- Après une consultation en ligne, une coupure réseau laisse accessibles les listes de vérification et les dernières mesures mises en cache. L’interface indique le mode hors connexion et affiche l’heure du dernier relevé disponible.
- Sans données en cache, l’interface indique leur indisponibilité. Les actions qui exigent le serveur, dont l’envoi du SOS, sont signalées comme indisponibles hors connexion.

## 4. Parcours utilisateurs principaux

1. **Préparer une sortie.** L’explorateur ouvre sa mission, repère les tâches obligatoires, vérifie ses ressources et ses équipements, consulte la carte et la météo, puis coche les préparatifs réalisés.
2. **Suivre une mission en cours.** L’explorateur ouvre le cockpit, consulte les mesures LifeBand datées et repère une alerte. Si la connexion se coupe, il voit l’heure du dernier relevé et sait que les mesures ne sont plus actualisées.
3. **Demander de l’aide.** L’explorateur déclenche le SOS et lit le résultat de transmission. Après enregistrement, le superviseur voit l’alerte critique au QG et l’acquitte. La résolution est une action distincte.
4. **Contrôler une anomalie.** Le superviseur ouvre une mesure signalée, compare la source et la correction proposée, puis enregistre une décision motivée. La mesure initiale reste accessible pour la relecture.

## 5. Périmètre proposé

- **Indispensable au MVP de la mission** — BF-01 à BF-09. La démonstration couvre la préparation d’une sortie, le suivi des mesures simulées, la gestion d’une donnée critique manquante ou invalide, le SOS et sa prise en charge au QG.
- **Livrables des défis associés** — BF-10 et BF-11. MCP et Litha ont leurs propres critères de livraison et restent attendus pour leurs défis, même si le parcours de mission peut être démontré indépendamment.
- **Fonctionnalité secondaire** — BF-12. La consultation hors connexion via la PWA complète le MVP. Dès le MVP, une coupure doit cependant être signalée et les mesures non actualisées doivent être identifiables pendant la session.

## 6. Exigences non fonctionnelles

| Domaine | Exigence vérifiable |
| --- | --- |
| Ergonomie | Sur smartphone, les alertes et le SOS se repèrent depuis le cockpit sans ouvrir de menu. Des libellés courts, des unités visibles et des zones tactiles espacées permettent d’utiliser l’interface en situation de fatigue extrême. |
| Accessibilité | Le statut des mesures et la gravité des alertes restent compréhensibles sans couleur. Les commandes ont un nom accessible et un indicateur de focus visible. Les parcours principaux sont vérifiables au clavier et les animations respectent la préférence de réduction des mouvements. |
| Sécurité | Les accès et les actions sensibles sont vérifiés côté serveur selon le rôle et les permissions. Les entrées invalides sont refusées, les décisions sensibles sont journalisées et les secrets restent hors du dépôt. |
| Disponibilité | Une interruption du réseau ou d’une source est signalée sans masquer les autres rubriques disponibles. Après reconnexion, les données ne sont présentées comme actualisées qu’après réception de nouvelles valeurs. |
| Fonctionnement hors ligne | Après perte de connexion, seules les données effectivement mises en cache sont consultables, avec leur fraîcheur. Une opération nécessitant le serveur ne reçoit aucune confirmation de réussite hors connexion. |
| Qualité Toyota TPS | Garder le parcours critique simple. Contrôler les mesures dès leur réception, rendre les anomalies visibles et tracer les décisions. Associer les contrôles aux tickets et consigner les écarts observés en démonstration ou en test pour alimenter les corrections suivantes. |

## 7. Règles métier critiques

1. **Validité.** Une mesure valide peut être exploitée. Une mesure invalide est exclue du calcul ou soumise à contrôle. Une mesure indisponible est signalée. Une mesure critique invalide ou indisponible ne doit jamais être interprétée comme une absence de danger ni produire un risque faible par défaut.
2. **Provenance et fraîcheur.** Les mesures simulées sont identifiées explicitement lors de leur consultation. L’horodatage et l’origine suivent la donnée. Une ancienne valeur conservée après une coupure ne constitue pas un nouveau relevé.
3. **Seuils et alertes.** Le calcul de risque utilise les seuils et les données exploitables prévus par les règles métier. Le silence d’un capteur ne vaut ni mesure normale ni résolution d’alerte.
4. **SOS.** L’explorateur déclenche le SOS. Le serveur l’enregistre durablement avant de confirmer l’envoi. L’acquittement par le superviseur indique la prise en charge, tandis que la résolution clôt l’alerte.
5. **Décisions.** Le superviseur autorisé motive l’acceptation ou le rejet d’une correction. La décision et la mesure d’origine restent traçables.
6. **Autorisations.** MCP applique les mêmes permissions et validations que l’API. Une action sensible exige une confirmation explicite.

## 8. Matrice de correspondance

Les cinq axes reprennent les intitulés de travail du README. Les intitulés officiels restent à confirmer. Les références numérotées pointent vers les tickets GitHub.

| Axe du défi | Fonctionnalités | Tickets GitHub |
| --- | --- | --- |
| Sujet principal — Assistance à l’explorateur | BF-01 Cockpit | [#13][i13], [#14][i14], [#15][i15], [#16][i16] |
| Sujet principal | BF-02 LifeBand | [#18][i18], [#19][i19], [#20][i20] |
| Sujet principal | BF-03 Ressources et BF-04 Équipements | [#25][i25], [#31][i31], [#32][i32] |
| Sujet principal | BF-05 Alertes et SOS, BF-08 Supervision QG | [#24][i24], [#25][i25], [#26][i26], [#27][i27], [#35][i35], [#36][i36] |
| Sujet principal | BF-06 Missions et listes de vérification | [#28][i28], [#29][i29], [#30][i30] |
| Sujet principal | BF-07 Météo et carte, BF-12 Consultation hors connexion | [#33][i33], [#34][i34], [#43][i43] |
| Data Detective | BF-09 Validation et traçabilité, BF-02 et BF-05 pour les effets des données invalides ou indisponibles | [#21][i21], [#22][i22], [#23][i23], [#24][i24] |
| Toyota TPS et SonarCloud | Contrôles transversaux sur BF-01 à BF-12, avec tests du parcours explorateur et des règles critiques | [#9][i9], [#17][i17], [#44][i44], [#45][i45], [#46][i46] |
| Intégration MCP | BF-10 Lecture et création de tâche autorisée | [#37][i37], [#38][i38], [#39][i39] |
| Litha Loader | BF-11 Bibliothèque de chargement accessible | [#40][i40], [#41][i41], [#42][i42] |

[i9]: https://github.com/namib-guard-team/namib-guard/issues/9
[i13]: https://github.com/namib-guard-team/namib-guard/issues/13
[i14]: https://github.com/namib-guard-team/namib-guard/issues/14
[i15]: https://github.com/namib-guard-team/namib-guard/issues/15
[i16]: https://github.com/namib-guard-team/namib-guard/issues/16
[i17]: https://github.com/namib-guard-team/namib-guard/issues/17
[i18]: https://github.com/namib-guard-team/namib-guard/issues/18
[i19]: https://github.com/namib-guard-team/namib-guard/issues/19
[i20]: https://github.com/namib-guard-team/namib-guard/issues/20
[i21]: https://github.com/namib-guard-team/namib-guard/issues/21
[i22]: https://github.com/namib-guard-team/namib-guard/issues/22
[i23]: https://github.com/namib-guard-team/namib-guard/issues/23
[i24]: https://github.com/namib-guard-team/namib-guard/issues/24
[i25]: https://github.com/namib-guard-team/namib-guard/issues/25
[i26]: https://github.com/namib-guard-team/namib-guard/issues/26
[i27]: https://github.com/namib-guard-team/namib-guard/issues/27
[i28]: https://github.com/namib-guard-team/namib-guard/issues/28
[i29]: https://github.com/namib-guard-team/namib-guard/issues/29
[i30]: https://github.com/namib-guard-team/namib-guard/issues/30
[i31]: https://github.com/namib-guard-team/namib-guard/issues/31
[i32]: https://github.com/namib-guard-team/namib-guard/issues/32
[i33]: https://github.com/namib-guard-team/namib-guard/issues/33
[i34]: https://github.com/namib-guard-team/namib-guard/issues/34
[i35]: https://github.com/namib-guard-team/namib-guard/issues/35
[i36]: https://github.com/namib-guard-team/namib-guard/issues/36
[i37]: https://github.com/namib-guard-team/namib-guard/issues/37
[i38]: https://github.com/namib-guard-team/namib-guard/issues/38
[i39]: https://github.com/namib-guard-team/namib-guard/issues/39
[i40]: https://github.com/namib-guard-team/namib-guard/issues/40
[i41]: https://github.com/namib-guard-team/namib-guard/issues/41
[i42]: https://github.com/namib-guard-team/namib-guard/issues/42
[i43]: https://github.com/namib-guard-team/namib-guard/issues/43
[i44]: https://github.com/namib-guard-team/namib-guard/issues/44
[i45]: https://github.com/namib-guard-team/namib-guard/issues/45
[i46]: https://github.com/namib-guard-team/namib-guard/issues/46
