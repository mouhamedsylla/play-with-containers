# 📚 Documentation Play-With-Containers

## Guide d'Apprentissage DevOps - Docker & Microservices

Cette documentation a été créée pour accompagner le projet **play-with-containers** et consolider les compétences nécessaires pour l'audit.

---

## 📖 Table des Matières

### Concepts Fondamentaux
1. [01-CONTAINERS-BASICS.md](./01-CONTAINERS-BASICS.md) - Conteneurs et Docker : Les Fondamentaux
2. [02-DOCKERFILE-AVANCE.md](./02-DOCKERFILE-AVANCE.md) - Dockerfile : Bonnes Pratiques et Optimisation
3. [03-DOCKER-COMPOSE.md](./03-DOCKER-COMPOSE.md) - Docker Compose : Orchestration Multi-Conteneurs
4. [04-DOCKER-NETWORK.md](./04-DOCKER-NETWORK.md) - Réseaux Docker : Communication Inter-Conteneurs
5. [05-DOCKER-VOLUMES.md](./05-DOCKER-VOLUMES.md) - Volumes Docker : Persistance des Données

### Architecture & Concepts Avancés
6. [06-MICROSERVICES.md](./06-MICROSERVICES.md) - Architecture Microservices
7. [07-RABBITMQ-QUEUES.md](./07-RABBITMQ-QUEUES.md) - RabbitMQ et Files de Messages
8. [08-API-GATEWAY.md](./08-API-GATEWAY.md) - API Gateway : Conception et Implémentation

### Pratique & Audit
9. [09-SECURITE-BEST-PRACTICES.md](./09-SECURITE-BEST-PRACTICES.md) - Sécurité et Bonnes Pratiques
10. [10-AUDIT-PREPARATION.md](./10-AUDIT-PREPARATION.md) - Préparation à l'Audit : Questions & Réponses

---

## 🎯 Objectifs d'Apprentissage

À la fin de ce projet, vous serez capable de :

- [ ] Expliquer la différence entre conteneurs et machines virtuelles
- [ ] Écrire des Dockerfiles optimisés (multi-stage builds)
- [ ] Configurer docker-compose pour orchestrer plusieurs services
- [ ] Mettre en place des réseaux Docker isolés
- [ ] Gérer la persistance avec les volumes Docker
- [ ] Comprendre l'architecture microservices
- [ ] Implémenter une communication asynchrone avec RabbitMQ
- [ ] Concevoir et implémenter une API Gateway
- [ ] Appliquer les bonnes pratiques de sécurité

---

## 🏗️ Architecture du Projet

```
                                    ┌──────────────────┐
                                    │   Client/User    │
                                    └────────┬─────────┘
                                             │ Port 3000
                                    ┌────────▼─────────┐
                                    │   API Gateway    │
                                    │  (api-gateway)   │
                                    └────────┬─────────┘
                          ┌──────────────────┼──────────────────┐
                          │                  │                  │
                 ┌────────▼────────┐ ┌───────▼───────┐ ┌───────▼───────┐
                 │  inventory-app  │ │  billing-app  │ │  rabbit-queue │
                 │    (Flask)      │ │   (Consumer)  │ │  (RabbitMQ)   │
                 └────────┬────────┘ └───────┬───────┘ └───────────────┘
                          │                  │
                 ┌────────▼────────┐ ┌───────▼───────┐
                 │  inventory-db   │ │  billing-db   │
                 │  (PostgreSQL)   │ │  (PostgreSQL) │
                 └─────────────────┘ └───────────────┘
```

---

## 📁 Structure du Projet Attendue

```
play-with-containers/
├── docker-compose.yml          # Orchestration de tous les services
├── .env                        # Variables d'environnement (NON versionné)
├── .gitignore                  # Exclusion du .env
├── README.md                   # Documentation principale
├── docs/                       # Cette documentation
├── api-gateway/                # Service API Gateway
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
├── inventory-app/              # Service Inventory
│   ├── Dockerfile
│   └── ...
├── billing-app/                # Service Billing
│   ├── Dockerfile
│   └── ...
├── inventory-db/               # Config DB Inventory (optionnel)
│   └── init.sql
└── billing-db/                 # Config DB Billing (optionnel)
    └── init.sql
```

---

## ⚡ Commandes Essentielles

```bash
# Construire et démarrer tous les services
docker-compose up --build

# Démarrer en arrière-plan
docker-compose up -d

# Voir les logs
docker-compose logs -f [service_name]

# Arrêter tous les services
docker-compose down

# Arrêter et supprimer les volumes
docker-compose down -v

# Reconstruire un service spécifique
docker-compose build [service_name]

# Voir les conteneurs en cours
docker ps

# Inspecter un conteneur
docker inspect [container_name]
```

---

## 📅 Progression Suggérée

| Jour | Objectif | Documentation |
|------|----------|---------------|
| 1 | Comprendre les conteneurs et Docker | 01, 02 |
| 2 | Maîtriser Docker Compose | 03 |
| 3 | Réseaux et Volumes | 04, 05 |
| 4 | Architecture Microservices | 06 |
| 5 | RabbitMQ et API Gateway | 07, 08 |
| 6 | Implémentation complète | Pratique |
| 7 | Révision et préparation audit | 09, 10 |

---

*Bonne chance pour votre projet ! 🚀*
11. [11-POSTGRESQL-BEST-PRACTICES.md](./11-POSTGRESQL-BEST-PRACTICES.md) - PostgreSQL : Bonnes Pratiques et Optimisation
