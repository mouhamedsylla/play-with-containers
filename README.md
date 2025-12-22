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

### 3. Construire et démarrer les services

```bash
# Construire les images
docker-compose build

# Démarrer tous les services
docker-compose up -d

# Vérifier que tout est lancé
docker-compose ps
```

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
docker-compose stop billing-app

# 2. Envoyer une commande (doit fonctionner quand même)
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":22,"number_of_items":10,"total_amount":50}'

# 3. Redémarrer billing-app
docker-compose start billing-app

# 4. Vérifier les logs (le message doit être traité)
docker-compose logs -f billing-app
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

---

## Structure du Projet

```
play-with-containers/
├── docker-compose.yml          # Orchestration de tous les services
├── .env                        # Variables d'environnement (NON versionné)
├── .env.example                # Template des variables
├── .gitignore                  # Exclusions Git
├── README.md                   # Ce fichier
│
├── docs/                       # Documentation complète
│   ├── 00-SOMMAIRE.md
│   ├── 01-CONTAINERS-BASICS.md
│   └── ...
│
├── api-gateway/                # API Gateway (Node.js/Express)
│   ├── Dockerfile
│   ├── package.json
│   ├── src/
│   │   ├── index.js
│   │   ├── routes/
│   │   └── services/
│   └── logs/
│
├── inventory-api/              # Service Inventory (Python/Flask)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── run.py
│   ├── app/
│   └── scripts/
│
└── billing-api/                # Service Billing (Python/Consumer)
    ├── Dockerfile
    ├── requirement.txt
    ├── run.py
    ├── app/
    └── alembic/
```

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
docker-compose exec inventory-app sh

# Redémarrer un service
docker-compose restart inventory-app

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
# Vérifier que billing-app tourne
docker-compose ps billing-app

# Vérifier les logs
docker-compose logs -f billing-app

# Vérifier la connexion à RabbitMQ
docker-compose exec billing-app ping rabbitmq
```

---

## Auteur

Votre nom - Projet DevOps Play with Containers

---

## Licence

Ce projet est à but éducatif.
