# SecMLOps : pipeline CI/CD sécurisé

Ce projet a été réalisé en équipe dans le cadre du module MLOps. Il consiste à mettre en place une chaîne d'intégration, de validation et de déploiement continus pour une application de détection des SMS indésirables.

Le modèle de classification est volontairement simple (TF-IDF et régression logistique). Notre objectif principal est d'automatiser son cycle de vie en intégrant des contrôles de qualité et de sécurité à chaque étape, depuis la modification du code jusqu'au déploiement de l'API.

## Architecture

```mermaid
flowchart TD
    A["GitHub : push ou pull request"] --> B["CI : Ruff, Pytest et couverture"]
    B --> C["Sécurité"]
    C --> D["Bandit : SAST"]
    C --> E["pip-audit : SCA"]
    C --> F["Gitleaks : secrets"]
    D --> G["Security Gate"]
    E --> G
    F --> G
    G --> H["DVC : entraînement et ML Quality Gate"]
    H --> I["Docker : build, smoke tests et Trivy"]
    I --> J["Publication sur GHCR"]
    J --> K["Déploiement Kubernetes"]
    K --> L["Validation RBAC et sécurité réseau"]
```

Le pipeline principal utilise des dépendances entre les jobs pour empêcher l'exécution des étapes suivantes lorsqu'une validation échoue. La publication et le déploiement dépendent également des conditions de branche définies dans les workflows.

## Technologies utilisées

| Technologie | Rôle |
| --- | --- |
| Git et GitFlow | Versionnement du code et collaboration |
| GitHub Actions | Automatisation des workflows |
| Python 3.12, scikit-learn | Préparation des données et classification des SMS |
| DVC | Reproductibilité du pipeline ML |
| Ruff, Pytest | Qualité du code, tests et couverture |
| Bandit, pip-audit, Gitleaks | Analyse du code, des dépendances et des secrets |
| Docker, Trivy | Conteneurisation et analyse des vulnérabilités de l'image |
| GHCR | Stockage des images Docker versionnées |
| FastAPI | API de prédiction |
| Kubernetes, Minikube | Déploiement local et disponibilité de l'application |
| Ingress, NetworkPolicy, RBAC | Routage, filtrage du trafic et contrôle des permissions |

## Organisation du dépôt

| Fichier ou dossier | Contenu |
| --- | --- |
| `src/` | Code de l'application et scripts Machine Learning |
| `data/` | Données du projet |
| `tests/` | Tests automatisés |
| `artifacts/` | Modèle et métriques produits par le pipeline |
| `dvc.yaml`, `dvc.lock`, `.dvc/` | Configuration et suivi du pipeline DVC |
| `Dockerfile` | Construction de l'image de l'application |
| `k8s/` | Manifestes Kubernetes |
| `.github/workflows/` | Workflows CI/CD et sécurité |
| `requirements.txt` | Dépendances Python |

## Installation et exécution locale

Prérequis : Git, Python 3.12. Docker est nécessaire pour les tests de l'image. Minikube et kubectl sont nécessaires uniquement pour le déploiement Kubernetes.

Cloner le projet et se placer sur la branche d'intégration :

```bash
git clone https://github.com/ikhlas88amine-ux/secmlops-spam.git
cd secmlops-spam
git switch develop
```

Créer un environnement Python sous Windows (CMD) :

```cmd
py -3.12 -m venv venv
venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install "pathspec==0.12.1" "dvc==3.59.2"
```

Sous Linux ou WSL, utiliser `python3.12 -m venv venv` puis `source venv/bin/activate` à la place des deux premières commandes.

### Reproduire le pipeline ML

```bash
dvc dag
dvc repro
```

Le pipeline prépare les données, entraîne le modèle et vérifie ses performances. Les fichiers `artifacts/model.joblib` et `artifacts/metrics.json` sont utilisés pour la livraison du modèle validé.

Le jeu de données utilisé est SMS Spam Collection (UCI). Les classes sont `ham` (message normal) et `spam` (message indésirable).

### Exécuter les vérifications

```bash
python -m compileall -q src
ruff check src tests
python -m pytest tests/ -v
```

Le workflow CI exige une couverture d'au moins 90 % du module `src.api`.

### Démarrer l'API

Après reproduction du pipeline :

```bash
uvicorn src.api:app --host 127.0.0.1 --port 8000
```

La documentation interactive de l'API est accessible à l'adresse [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Pour vérifier le service, utiliser la route `GET /health`. La route `POST /predict` reçoit un objet JSON :

```json
{
  "message": "Congratulations! You won a free prize."
}
```

L'API retourne la classe prédite.

## Workflows GitHub Actions

| Workflow | Responsabilité |
| --- | --- |
| `pipeline.yml` | Orchestre l'ensemble des workflows réutilisables |
| `ci.yml` | Vérifie la syntaxe, le lint, les tests et la couverture |
| `security.yml` | Exécute Bandit, pip-audit et Gitleaks en parallèle, puis le Security Gate |
| `ml-validation-docker.yml` | Reproduit le pipeline DVC, contrôle le F1-score, construit et analyse l'image Docker, puis la publie |
| `deploy.yml` | Déploie l'image validée et teste la configuration de sécurité Kubernetes |

Les contrôles de sécurité sont complémentaires :

- **SAST (Static Application Security Testing)** : Bandit détecte des usages risqués dans le code Python. Le workflow recherche les problèmes de gravité moyenne ou élevée.
- **SCA (Software Composition Analysis)** : pip-audit recherche les vulnérabilités connues dans les dépendances.
- **Secret scanning** : Gitleaks recherche les secrets exposés dans l'historique Git.

Le Security Gate ne valide la sécurité que si les trois jobs réussissent. Le ML Quality Gate vérifie ensuite que le modèle satisfait le seuil F1 défini dans le projet.

Trivy analyse l'image Docker avant sa publication. L'image analysée est conservée et publiée sans reconstruction, avec un tag associé au SHA du commit, afin de déployer la version effectivement contrôlée.

## Déploiement et sécurité Kubernetes

Le déploiement est exécuté sur le cluster Minikube de l'équipe, par un self-hosted runner. Les autres phases utilisent des runners hébergés par GitHub.

Environnement à préparer sur la machine du runner :

- Minikube démarré et kubectl connecté au bon cluster.
- Contrôleur Ingress installé et opérationnel.
- Solution réseau compatible avec NetworkPolicy.
- Accès à l'image publiée dans le registre GHCR.
- Runner connecté au dépôt et réservé aux workflows de confiance.

Le job de déploiement applique les manifestes du dossier `k8s/` et utilise l'image associée au commit validé. Le Deployment maintient deux réplicas de l'API. Le Service ClusterIP fournit un accès interne stable. Ingress configure le point d'entrée HTTP, NetworkPolicy filtre le trafic et RBAC limite les permissions Kubernetes.

Le workflow vérifie notamment l'état du déploiement, les permissions du compte de service et les communications réseau autorisées ou interdites.

Commandes de vérification sur le cluster :

```bash
kubectl get pods -n sms-classifier
kubectl get svc,ingress,networkpolicy -n sms-classifier
kubectl rollout status deployment/sms-classifier -n sms-classifier
```

## Organisation du travail

| Branche de contribution | Partie |
| --- | --- |
| `feature/ci` | Intégration continue |
| `feature/security` | Analyse de sécurité et Security Gate |
| `feature/docker` | Pipeline ML, image Docker et Trivy |
| `feature/k8s` | Kubernetes et livraison continue |
| `feature/network` | Sécurité réseau et contrôle d'accès |
| `feature/integration` | Mise en commun des workflows |

Les contributions sont regroupées sur `develop` par Pull Request. La branche `main` est destinée aux versions stables.

## Bilan

Le projet reprend les notions étudiées dans les quatre premiers labs : organisation du cycle de vie ML, GitFlow, DVC et automatisation avec GitHub Actions. Il les complète par des contrôles de sécurité du code, des dépendances, des secrets, de l'image Docker et du réseau Kubernetes.

Les démonstrations consistent à observer le comportement du pipeline en cas de réussite et d'échec. Les résultats détaillés de chaque exécution sont disponibles dans l'onglet [Actions du dépôt](https://github.com/ikhlas88amine-ux/secmlops-spam/actions).
