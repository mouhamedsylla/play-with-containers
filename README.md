# 🐳 Play with Containers

Architecture microservices avec Docker, Docker Compose, RabbitMQ et API Gateway.

## 📋 Table des Matières

- [Description](#description)
- [Architecture](#architecture)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Tests](#tests)
- [Documentation](#documentation)
- [Structure du Projet](#structure-du-projet)

---

## Description

Ce projet implémente une architecture microservices complète avec :
- **API Gateway** : Point d'entrée unique (Node.js/Express)
- **Inventory Service** : Gestion des films (Python/Flask)
- **Billing Service** : Traitement des commandes (Python/Consumer RabbitMQ)
- **RabbitMQ** : File de messages pour communication asynchrone
- **PostgreSQL** : 2 bases de données (inventory + billing)

---

## Architecture

```
                    Client (Postman, Browser)
                              │
                              │ Port 3000
                              ▼
                   ┌──────────────────┐
                   │   API Gateway    │
                   │  (Express.js)    │
                   └────────┬─────────┘
                            │
      ┌─────────────────────┼─────────────────────┐
      │                     │                     │
      │ REST API            │ RabbitMQ            │
      ▼                     ▼                     ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│ Inventory   │     │   RabbitMQ   │     │  Billing    │
│  Service    │     │    Queue     │     │  Service    │
│  (Flask)    │     │              │     │ (Consumer)  │
└──────┬──────┘     └──────────────┘     └──────┬──────┘
       │                                         │
┌──────▼──────┐                          ┌──────▼──────┐
│ Inventory   │                          │  Billing    │
│ PostgreSQL  │                          │ PostgreSQL  │
└─────────────┘                          └─────────────┘
```

---

## Prérequis

- **Docker** : 20.10+
- **Docker Compose** : 2.0+
- **Git**

### Installation Docker

#### macOS
```bash
# Télécharger Docker Desktop
https://www.docker.com/products/docker-desktop
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose

# Démarrer Docker
sudo systemctl start docker
sudo systemctl enable docker
```

---

## Installation

### 1. Cloner le projet

```bash
git clone <votre-repo>
cd play-with-containers
```

### 2. Configurer les variables d'environnement

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer .env avec vos propres valeurs
nano .env
```

**⚠️ SÉCURITÉ - BONNES PRATIQUES** :

#### Gestion des Secrets

1. **Fichier .env (Développement)** :
   - ✅ Le fichier `.env` est déjà dans `.gitignore`
   - ✅ Ne JAMAIS commiter de credentials en clair
   - ✅ Utiliser `.env.example` avec des valeurs factices (`CHANGE_ME`)
   - ✅ Docker Compose charge automatiquement le fichier `.env`

2. **Pourquoi c'est important** :
   - 🔒 Évite l'exposition des credentials dans l'historique Git
   - 🔒 Permet des credentials différents par environnement (dev/staging/prod)
   - 🔒 Conforme aux standards OWASP et ISO 27001
   - 🔒 Évite les fuites de sécurité si le repo devient public

3. **Pour la Production** (alternatives recommandées) :
   ```bash
   # Docker Secrets (Docker Swarm)
   docker secret create db_password password.txt
   
   # HashiCorp Vault
   vault kv put secret/myapp/db password="secure_pass"
   
   # Cloud Provider Secrets
   # - AWS Secrets Manager
   # - Azure Key Vault
   # - Google Secret Manager
   ```

4. **Ce qui NE DOIT JAMAIS être committé** :
   - ❌ Mots de passe en clair dans `docker-compose.yml`
   - ❌ Clés API dans le code source
   - ❌ Tokens d'authentification
   - ❌ Certificats privés (.key, .pem)
   - ❌ Fichiers `.env` contenant les vraies valeurs

**Variables disponibles** :
- `INVENTORY_DB_*` : Configuration base de données Inventory
- `BILLING_DB_*` : Configuration base de données Billing  
- `RABBITMQ_*` : Credentials RabbitMQ
- `GATEWAY_PORT` : Port d'écoute de l'API Gateway
- `INVENTORY_API_*` : Configuration du service Inventory

### 3. Construire et démarrer les services

#### Option 1 : Build + Démarrage en une commande (Recommandé)

```bash
# Construire ET démarrer tous les services
docker-compose up -d --build

# Vérifier que tout est lancé
docker-compose ps
```

#### Option 2 : Build séparé

```bash
# Construire les images
docker-compose build

# Démarrer tous les services
docker-compose up -d

# Vérifier que tout est lancé
docker-compose ps
```

#### 📚 Pourquoi builder dans docker-compose.yml ?

**Avantages de la directive `build:` dans docker-compose** :

1. **Mises à jour automatiques** :
   ```bash
   # Reconstruit automatiquement si le code source a changé
   docker-compose up -d --build
   ```
   - Détecte les changements dans le `context` (dossier source)
   - Reconstruit uniquement les services modifiés
   - Pas besoin de builder manuellement avec `docker build`

2. **Gestion centralisée** :
   ```yaml
   services:
     inventory-api:
       build:
         context: ./inventory-api      # Dossier source
         dockerfile: Dockerfile         # Dockerfile à utiliser
       image: inventory-api:latest      # Nom de l'image résultante
   ```
   - Configuration du build au même endroit que l'orchestration
   - Arguments de build passés facilement via `args:`
   - Cohérence entre les environnements

3. **Workflow de développement optimisé** :
   ```bash
   # Développeur modifie le code Python
   vim inventory-api/app/api/movies.py
   
   # Redémarre avec les derniers changements
   docker-compose up -d --build inventory-api
   
   # VS manuellement :
   # docker build -t inventory-api:latest ./inventory-api
   # docker-compose up -d inventory-api
   ```

4. **Cache intelligent** :
   - Docker Compose utilise le cache des layers
   - Seules les couches modifiées sont reconstruites
   - Build rapide en développement

**Comparaison** :

| Méthode | Commande | Cas d'usage |
|---------|----------|-------------|
| **Build dans compose** | `docker-compose up --build` | ✅ Développement, CI/CD |
| **Build manuel** | `docker build -t name .` | ⚠️ Images standalone, production |
| **Pull image** | `image: nginx:latest` | ✅ Images publiques (nginx, postgres) |

**Note** : En production, on peut pré-builder les images et les push sur un registry, puis utiliser uniquement `image:` sans `build:`.

### 4. Vérifier les logs

```bash
# Logs de tous les services
docker-compose logs -f

# Logs d'un service spécifique
docker-compose logs -f api-gateway
docker-compose logs -f inventory-app
docker-compose logs -f billing-app
```

---

## Utilisation

### Endpoints API

Tous les endpoints sont accessibles via l'API Gateway sur `http://localhost:3000`

#### Inventory (Films)

```bash
# Récupérer tous les films
curl http://localhost:3000/api/movies

# Récupérer un film par ID
curl http://localhost:3000/api/movies/1

# Créer un film
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception",
    "description": "A thief who steals corporate secrets..."
  }'

# Modifier un film
curl -X PUT http://localhost:3000/api/movies/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception (Updated)",
    "description": "New description"
  }'

# Supprimer un film
curl -X DELETE http://localhost:3000/api/movies/1
```

#### Billing (Commandes)

```bash
# Créer une commande (envoyée à RabbitMQ)
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 20,
    "number_of_items": 5,
    "total_amount": 250
  }'
```

#### Health Check

```bash
# Vérifier la santé de l'API Gateway
curl http://localhost:3000/health
```

---

## Tests

### Test de Résilience RabbitMQ

```bash
# 1. Arrêter le service billing
docker-compose stop billing-api

# 2. Envoyer une commande (doit fonctionner quand même)
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":22,"number_of_items":10,"total_amount":50}'

# 3. Redémarrer billing-api
docker-compose start billing-api

# 4. Vérifier les logs (le message doit être traité)
docker-compose logs -f billing-api
```

### Test de Persistance des Données

```bash
# 1. Créer des données
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","description":"Test movie"}'

# 2. Arrêter les conteneurs (SANS supprimer les volumes)
docker-compose down

# 3. Redémarrer
docker-compose up -d

# 4. Vérifier que les données sont toujours là
curl http://localhost:3000/api/movies
```

---

## Documentation

Une documentation complète est disponible dans le dossier `docs/` :

- [00-SOMMAIRE.md](./docs/00-SOMMAIRE.md) - Table des matières
- [01-CONTAINERS-BASICS.md](./docs/01-CONTAINERS-BASICS.md) - Conteneurs et Docker
- [02-DOCKERFILE-AVANCE.md](./docs/02-DOCKERFILE-AVANCE.md) - Dockerfile avancé
- [03-DOCKER-COMPOSE.md](./docs/03-DOCKER-COMPOSE.md) - Docker Compose
- [04-DOCKER-NETWORK.md](./docs/04-DOCKER-NETWORK.md) - Réseaux Docker
- [05-DOCKER-VOLUMES.md](./docs/05-DOCKER-VOLUMES.md) - Volumes Docker
- [06-MICROSERVICES.md](./docs/06-MICROSERVICES.md) - Architecture Microservices
- [07-RABBITMQ-QUEUES.md](./docs/07-RABBITMQ-QUEUES.md) - RabbitMQ
- [08-API-GATEWAY.md](./docs/08-API-GATEWAY.md) - API Gateway
- [09-SECURITE-BEST-PRACTICES.md](./docs/09-SECURITE-BEST-PRACTICES.md) - Sécurité
- [10-AUDIT-PREPARATION.md](./docs/10-AUDIT-PREPARATION.md) - Préparation Audit
- [11-POSTGRESQL-BEST-PRACTICES.md](./docs/11-POSTGRESQL-BEST-PRACTICES.md) - PostgreSQL Best Practices

---

## Structure du Projet

```
play-with-containers/
├── docker-compose.yml          # Orchestration de tous les services
├── .env                        # Variables d'environnement (NON versionné)
├── .env.example                # Template des variables
├── .gitignore                  # Exclusions Git
├── README.md                   # Ce fichier
├── test.md                     # Fichier de test
│
├── docs/                       # Documentation complète
│   ├── 00-SOMMAIRE.md
│   ├── 01-CONTAINERS-BASICS.md
│   ├── 02-DOCKERFILE-AVANCE.md
│   ├── 03-DOCKER-COMPOSE.md
│   ├── 04-DOCKER-NETWORK.md
│   ├── 05-DOCKER-VOLUMES.md
│   ├── 06-MICROSERVICES.md
│   ├── 07-RABBITMQ-QUEUES.md
│   ├── 08-API-GATEWAY.md
│   ├── 09-SECURITE-BEST-PRACTICES.md
│   ├── 10-AUDIT-PREPARATION.md
│   └── 11-POSTGRESQL-BEST-PRACTICES.md
│
├── api-gateway/                # API Gateway (Python/Flask)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── run.py
│   ├── api-gateway-env/        # Environnement virtuel Python
│   ├── app/
│   │   ├── __init__.py
│   │   ├── middleware/         # Logger et middleware
│   │   ├── routes/             # Routes API
│   │   │   ├── billing.py
│   │   │   ├── health.py
│   │   │   ├── inventory.py
│   │   │   └── proxy.py
│   │   └── services/           # Services RabbitMQ
│   └── logs/                   # Logs de l'application
│
├── inventory-api/              # Service Inventory (Python/Flask)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── run.py
│   ├── movies-2010s.json       # Données de films
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── api/                # Endpoints REST
│   │   │   └── movies.py
│   │   ├── models/             # Modèles SQLAlchemy
│   │   │   └── movie.py
│   │   ├── schemas/            # Schémas de validation
│   │   │   └── movie.py
│   │   └── services/           # Logique métier
│   │       └── movie_service.py
│   └── scripts/                # Scripts d'initialisation DB
│       ├── db_create.sh
│       ├── db_seed.sh
│       ├── init_db.py
│       ├── movies.sql
│       └── migrations/         # Migrations Alembic
│
├── inventory-db/               # Init SQL Inventory
│   └── init.sql
│
├── billing-api/                # Service Billing (Python/Consumer RabbitMQ)
│   ├── Dockerfile
│   ├── requirement.txt
│   ├── run.py
│   ├── alembic.ini             # Configuration Alembic
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models/             # Modèles SQLAlchemy
│   │   │   └── orders.py
│   │   └── rabbitClient/       # Client RabbitMQ
│   │       └── client.py
│   ├── alembic/                # Migrations de base de données
│   │   ├── env.py
│   │   └── versions/
│   │       └── faaa50f0af8a_création_table_orders.py
│   └── scripts/                # Scripts utilitaires
│       ├── db_create.sh
│       ├── init_db.py
│       └── rabbit_container_start.sh
│
└── billing-db/                 # Init SQL Billing
    └── init.sql
```

---

## Configuration Docker

### Restart Policy

Tous les containers sont configurés avec la politique de redémarrage `on-failure:0` :
- Les containers ne redémarrent **pas automatiquement** en cas d'échec
- Permet un meilleur contrôle en environnement de développement
- Facilite le debugging des erreurs

Pour modifier cette politique, éditez `docker-compose.yml` :
```yaml
services:
  mon-service:
    restart: "always"          # Toujours redémarrer
    restart: "on-failure:3"    # Max 3 redémarrages sur échec
    restart: "unless-stopped"  # Toujours sauf si arrêt manuel
```

### Volumes Persistants

- `inventory-db-data` : Données PostgreSQL Inventory
- `billing-db-data` : Données PostgreSQL Billing

Les données survivent aux redémarrages des containers.

---

## 🔐 Bonnes Pratiques de Sécurité

### 1. Gestion des Secrets

#### ✅ Ce qui est fait dans ce projet

```yaml
# ❌ MAUVAIS - Credentials en clair
services:
  db:
    environment:
      POSTGRES_PASSWORD: "mySecretPassword123"

# ✅ BON - Variables d'environnement
services:
  db:
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
```

**Fichiers concernés** :
- ✅ `.env` → Dans `.gitignore` (credentials réels)
- ✅ `.env.example` → Versionné (template avec `CHANGE_ME`)
- ✅ `docker-compose.yml` → Références `${VARIABLE}` uniquement

#### 🚀 Solutions avancées (Production)

1. **Docker Secrets** (Swarm mode) :
   ```yaml
   services:
     db:
       secrets:
         - db_password
   secrets:
     db_password:
       external: true
   ```

2. **HashiCorp Vault** :
   ```bash
   # Stocker
   vault kv put secret/db password="secure_pass"
   
   # Récupérer
   export DB_PASS=$(vault kv get -field=password secret/db)
   ```

3. **Cloud Secrets Managers** :
   - AWS Secrets Manager
   - Azure Key Vault  
   - Google Cloud Secret Manager
   - Rotation automatique des secrets
   - Audit trail complet

### 2. Principe du Moindre Privilège

```dockerfile
# ✅ BON - Utilisateur non-root
FROM python:3.11-slim
RUN useradd -m -u 1000 appuser
USER appuser

# ❌ MAUVAIS - Root par défaut
FROM python:3.11-slim
COPY . /app
CMD ["python", "app.py"]
```

### 3. Images de Base Sécurisées

```dockerfile
# ✅ Préférer les images -alpine (plus légères, moins de surface d'attaque)
FROM python:3.11-alpine
FROM postgres:15-alpine

# ✅ Toujours spécifier la version (éviter :latest en prod)
FROM node:18.17.1-alpine

# ❌ Éviter les versions non spécifiées
FROM ubuntu:latest
```

### 4. Scan de Vulnérabilités

```bash
# Scanner les images avec Docker Scout
docker scout cves inventory-api:latest

# Ou Trivy
trivy image inventory-api:latest

# Ou Snyk
snyk container test inventory-api:latest
```

### 5. Exposition des Ports

```yaml
# ✅ BON - Services internes non exposés
inventory-api:
  # ports: # Commenté - accès via API Gateway uniquement
  networks:
    - app-network

# ✅ Seul le Gateway est exposé
api-gateway:
  ports:
    - "3000:3000"  # Point d'entrée unique
```

### 6. Checklist Sécurité

- [ ] `.env` dans `.gitignore`
- [ ] Pas de credentials en clair dans les fichiers versionnés
- [ ] Images avec versions spécifiques (pas de `:latest` en prod)
- [ ] Utilisateurs non-root dans les Dockerfiles
- [ ] Ports minimaux exposés (principe du moindre privilège)
- [ ] Volumes avec permissions appropriées
- [ ] Scan régulier des vulnérabilités
- [ ] Logs ne contenant pas de données sensibles
- [ ] TLS/SSL activé pour les communications externes
- [ ] Restart policy adaptée (`on-failure` avec limite)

---

## Commandes Utiles

```bash
# Démarrer tous les services
docker-compose up -d

# Arrêter tous les services
docker-compose down

# Arrêter et supprimer les volumes (⚠️ perte de données)
docker-compose down -v

# Reconstruire les images
docker-compose build

# Voir les logs
docker-compose logs -f

# Voir les conteneurs en cours
docker-compose ps

# Accéder au shell d'un conteneur
docker-compose exec api-gateway sh
docker-compose exec inventory-api sh
docker-compose exec billing-api sh

# Redémarrer un service
docker-compose restart inventory-api

# Voir l'utilisation des ressources
docker stats
```

---

## Troubleshooting

### Les conteneurs ne démarrent pas

```bash
# Vérifier les logs
docker-compose logs

# Vérifier que les ports ne sont pas déjà utilisés
lsof -i :3000
lsof -i :5432
lsof -i :5672

# Nettoyer et redémarrer
docker-compose down -v
docker-compose up --build
```

### Erreur de connexion à la base de données

```bash
# Vérifier que les bases sont prêtes
docker-compose ps

# Attendre quelques secondes pour l'initialisation
# Vérifier les logs des bases
docker-compose logs inventory-db
docker-compose logs billing-db
```

### Messages RabbitMQ non traités

```bash
# Vérifier que billing-api tourne
docker-compose ps billing-api

# Vérifier les logs
docker-compose logs -f billing-api

# Vérifier la connexion à RabbitMQ
docker-compose exec billing-api ping rabbitmq
```

---

## Auteur

Mouhamadou SYLLA - Projet DevOps Play with Containers

---

## Licence

Ce projet est à but éducatif.
