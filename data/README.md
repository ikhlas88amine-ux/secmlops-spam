
# SecMLOps - SMS Spam Detection

## Objectif

Mettre en place une chaine CI/CD securisee pour le
deploiement d'un modele Machine Learning sur Kubernetes.

Le modele de classification de SMS sert de support
pour tester la chaine SecMLOps.

## Technologies

- Python 3.12
- Scikit-learn
- FastAPI
- Pytest
- Git et GitHub Actions
- DVC
- Bandit, pip-audit et Gitleaks
- Docker et Trivy
- Kubernetes et kubeadm
- Ingress, Egress, Network Policies et RBAC

## Installation

    python -m venv venv
    venv\Scripts\activate.bat
    pip install -r requirements.txt

## Telechargement des donnees

    mkdir data
    curl.exe -L --fail "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip" -o data\sms_spam.zip
    python -m zipfile -e data\sms_spam.zip data

## Pipeline ML

    python src/prepare.py
    python src/train.py
    python src/evaluate.py

## Resultats du modele

| Metrique | Score |
|----------|-------|
| Accuracy | 97.39 % |
| Precision | 88.24 % |
| Recall | 91.60 % |
| F1-score | 89.89 % |

Seuil F1 propose pour le Quality Gate : 0.85.

## Demarrage de l'API

    python -m uvicorn src.api:app --reload

Documentation : http://127.0.0.1:8000/docs

## Tests automatiques

    python -m pytest tests/ -v

Resultat initial : 7 tests reussis.

## Etat du projet

Le modele, l'API et les tests locaux sont fonctionnels.
La chaine CI/CD et le deploiement securise sur Kubernetes
seront integres dans les prochaines etapes.
