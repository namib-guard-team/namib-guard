# Contribuer à NAMIB GUARD

## Branches

- `develop` rassemble les contributions de l’équipe. Crée chaque branche de travail à partir de sa version à jour.
- `main` contient les versions livrées. Pour préparer une livraison, ouvre une demande de fusion de `develop` vers `main`.
- Utilise une branche par ticket, par exemple `docs/ng-001-workflow-git`, `feature/ng-018-lifeband` ou `fix/ng-021-validation`.

## Traiter un ticket

Depuis le dépôt cloné, crée ta branche de travail.

```bash
git switch develop
git pull --ff-only origin develop
git switch -c docs/ng-001-workflow-git
```

Stage uniquement les fichiers du ticket, puis vérifie ce qui va entrer dans le commit. Garde les mots de passe, jetons et fichiers de configuration locaux hors du dépôt.

```bash
git add CONTRIBUTING.md
git diff --cached
git diff --cached --check
git commit -m "docs: documenter le flux Git (NG-001)"
git push -u origin docs/ng-001-workflow-git
```

Sur GitHub, ouvre une demande de fusion vers `develop`. Indique le numéro du ticket GitHub (par exemple `Refs #2` pour NG-001), les changements et les vérifications effectuées. Demande une relecture. Une fois la demande approuvée et les vérifications disponibles au vert, fusionne-la dans `develop` et mets à jour le ticket.

## Livrer sur main

Ouvre une demande de fusion de `develop` vers `main`. Indique les changements livrés et les résultats des vérifications. Après la relecture et la validation de la livraison, fusionne la demande dans `main`.

## Messages de commit

Utilise le format `type: description (NG-xxx)`. Décris le changement en une phrase courte. Utilise `feat` pour une fonctionnalité, `fix` pour une correction, `docs` pour la documentation, `test` pour les tests et `ci` pour l’intégration continue.

- `feat: simuler les mesures LifeBand (NG-018)`
- `test: couvrir les mesures manquantes (NG-021)`
