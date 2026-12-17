# Part 3 — Validation ML et conteneurisation

## Responsabilités

Cette partie implémente DVC, le ML Quality Gate, Docker et Trivy, en s'intégrant aux contrôles CI (Pytest) et sécurité (Bandit, pip-audit, Gitleaks) définis dans les branches dédiées.

## Pipeline DVC

`dvc.yaml` déclare les étapes Prepare → Train → Evaluate. Les artefacts DVC sont écrits sous `artifacts/` pour ne pas écraser les fichiers historiques déjà suivis par Git sur `main`.

## Quality Gate

Le critère est le F1 de la classe positive `spam`, avec le seuil de départ `0.85` déjà proposé dans `data/README.md`. Le seuil vient de `params.yaml` et est injecté dans la commande d'évaluation via le paramètre DVC. Un score inférieur écrit quand même les métriques pour diagnostic, puis retourne un code de sortie non nul : le stage DVC et le job GitHub échouent.

## Conteneurisation

L'image utilise le modèle produit par DVC, l'API FastAPI existante et un utilisateur non-root. `MODEL_PATH` permet de conserver le chemin de modèle historique pour les tests locaux, tout en faisant servir dans Docker le modèle validé par DVC. Le healthcheck vérifie `/health`.

## Trivy

Le workflow scanne le conteneur (vulnérabilités OS et bibliothèques) et bloque les vulnérabilités CRITICAL. Il ne publie pas l'image.

## Handoff

Après succès ML + Docker + Trivy, le job Registry/CD (partie 4) peut récupérer l'image et la publier selon le nom de registre, les tags et les secrets définis par l'équipe Kubernetes. Aucun registre ni secret fictif n'est ajouté ici.
