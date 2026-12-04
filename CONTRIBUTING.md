# Contribuer à NAMIB GUARD

## Branches

- `develop` rassemble les contributions de l’équipe. Crée une branche de travail par ticket à partir de `develop`.
- `main` contient les versions livrées. Une livraison passe par une demande de fusion de `develop` vers `main`.
- Indique le numéro du ticket dans le nom de la branche, par exemple `docs/NG-001-git-workflow` ou `feat/NG-018-lifeband`.

## Travailler sur un ticket

Actualise les références GitHub et GitLab, puis vérifie que les deux branches `develop` pointent vers le même commit avant de créer ta branche.

```bash
git fetch github
git fetch origin
git rev-parse github/develop origin/develop
git switch -c docs/NG-001-git-workflow --no-track github/develop
```

Si les deux identifiants diffèrent, confirme avec l’équipe quelle base utiliser avant de créer la branche.

Effectue les modifications et les vérifications en local. Ajoute uniquement les fichiers du ticket, relis le diff et garde les secrets hors du dépôt.

```bash
git add CONTRIBUTING.md
git diff --cached --check
git diff --cached
git commit -m "docs(git): document branch workflow [NG-001]"
git push -u double docs/NG-001-git-workflow
```

Le remote `double` publie sur GitHub et sur GitLab. Vérifie le résultat pour les deux destinations. Une publication peut réussir sur l’une et échouer sur l’autre.

Ouvre une demande de fusion vers `develop`. Indique le ticket, les changements et les vérifications. Après relecture et validation, fusionne la branche dans `develop`.

## Livrer sur main

Ouvre une demande de fusion de `develop` vers `main`. Indique les changements livrés et les résultats des vérifications. Après relecture et validation, fusionne la demande.

## Messages de commit

Utilise le format `type(scope): description [NG-XXX]`. Le type indique la nature du changement, le scope nomme le composant et le numéro correspond au ticket.

- `docs(readme): describe project scope [NG-003]`
- `feat(cockpit): add resource indicators [NG-014]`
- `feat(iot): implement LifeBand simulator [NG-018]`
- `fix(safety): handle missing readings [NG-024]`
- `test(api): cover mission endpoints [NG-029]`
- `chore(ci): configure coverage reports [NG-017]`
