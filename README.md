# SecMLOps — Partie 3 : Validation ML et conteneurisation
 
Cette partie couvre **DVC, Quality Gate, Docker et Trivy**. Elle garantit qu'aucun modèle de faible qualité et qu'aucune image Docker vulnérable ne peut être livrée à l'étape de déploiement (partie 4).
 
Le modèle de classification de SMS (Spam/Ham) ne sert que de support.
 
## 1. Périmètre
 
| Inclus | Hors périmètre |
|---|---|
| Pipeline DVC reproductible (prepare, train, evaluate) | Tests Pytest et GitFlow (partie 1) |
| Quality Gate sur le F1-score | Bandit, pip-audit, Gitleaks (partie 2) |
| Construction et smoke test de l'image Docker | Push vers le registre, déploiement Kubernetes (partie 4) |
| Analyse de l'image avec Trivy | Network Policies, RBAC, Ingress (partie 5) |
 
## 2. Fichiers de la partie 3
 
```
.github/workflows/ml-validation-docker.yml   Workflow CI de cette partie
dvc.yaml                                      Définition du pipeline DVC
params.yaml                                   Paramètres (seuil F1 minimal)
requirements-runtime.txt                      Dépendances de l'image (sans DVC ni outils de test)
Dockerfile                                    Image de l'API
.dockerignore                                 Exclusions du contexte de build
src/prepare.py  src/train.py  src/evaluate.py  src/api.py
artifacts/                                    Sorties du pipeline (model.joblib, test.csv, metrics.json)
```
 
## 3. Fonctionnement
 
```
Push / Pull Request
      │
      ▼
Job 1 : ml-validation
   dvc repro  →  prepare  →  train  →  evaluate (Quality Gate)
      │            F1 spam >= 0,85 ?  non → échec, la chaîne s'arrête
      ▼
   artefact « validated-ml-artifacts » (model.joblib, metrics.json)
      │
      ▼
Job 2 : docker-security  (needs: ml-validation)
   téléchargement du modèle validé
   docker build  →  smoke test (/health, /predict)  →  Trivy
      │            vulnérabilité CRITICAL ? oui → échec
      ▼
   image secmlops-spam:<sha> validée
```
 
### 3.1 Pipeline DVC
 
| Stage | Entrée | Sortie |
|---|---|---|
| `prepare` | `data/SMSSpamCollection` | `artifacts/raw.csv` |
| `train` | `artifacts/raw.csv` | `artifacts/model.joblib`, `artifacts/test.csv` |
| `evaluate` | modèle et jeu de test | `artifacts/metrics.json` |
 
Modèle : TF-IDF et régression logistique, découpage 80/20 stratifié, `random_state=42`.
 
### 3.2 Quality Gate
 
- Métrique : F1-score de la classe `spam`.
- Seuil : `ml.min_f1` dans `params.yaml` (**0,85**).
- Si F1 < seuil, `evaluate.py` retourne le code 1, `dvc repro` échoue et le job Docker n'est jamais exécuté.
 
### 3.3 Image Docker
 
- Base `python:3.12-slim`, dépendances limitées à `requirements-runtime.txt`.
- Exécution avec un utilisateur non-root (UID 10001).
- `HEALTHCHECK` intégré, port exposé : 8000.
- Le modèle intégré est celui qui a passé le Quality Gate (`MODEL_PATH=/app/artifacts/model.joblib`).
 
### 3.4 Trivy
 
- Cible : l'image `secmlops-spam:<sha>` construite dans le job.
- Seuil bloquant : vulnérabilités **CRITICAL** (`exit-code: 1`), vulnérabilités sans correctif ignorées (`ignore-unfixed`).
- Le seuil pourra être relevé à `HIGH,CRITICAL` si l'équipe le décide.
 
## 4. Exécution locale
 
```bash
python -m pip install -r requirements-runtime.txt
python -m pip install "dvc==3.59.2" "pathspec==0.12.1"
 
dvc repro                          # pipeline et Quality Gate
 
docker build -t secmlops-spam:local .
docker run --rm -p 8000:8000 secmlops-spam:local
```
