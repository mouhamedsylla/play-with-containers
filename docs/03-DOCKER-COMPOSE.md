# 🎼 Docker Compose : Orchestration Multi-Conteneurs

## Table des Matières
1. [Qu'est-ce que Docker Compose ?](#quest-ce-que-docker-compose-)
2. [Structure d'un fichier docker-compose.yml](#structure-dun-fichier-docker-composeyml)
3. [Services](#services)
4. [Networks](#networks)
5. [Volumes](#volumes)
6. [Variables d'Environnement](#variables-denvironnement)
7. [Dépendances entre Services](#dépendances-entre-services)
8. [Commandes Docker Compose](#commandes-docker-compose)
9. [Exemple Complet](#exemple-complet)

---

## Qu'est-ce que Docker Compose ?

### Définition
**Docker Compose** est un outil pour définir et exécuter des applications multi-conteneurs. Avec un seul fichier YAML, vous configurez tous les services de votre application, puis avec une seule commande, vous créez et démarrez tous les services.

### Problème Sans Docker Compose

```bash
# Démarrer manuellement chaque conteneur...
docker network create app-network
docker volume create inventory-db-data
docker volume create billing-db-data

docker run -d --name inventory-db \
  --network app-network \
  -v inventory-db-data:/var/lib/postgresql/data \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=pass \
  postgres:15-alpine

docker run -d --name billing-db \
  --network app-network \
  -v billing-db-data:/var/lib/postgresql/data \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=pass \
  postgres:15-alpine

# ... et encore 4 autres conteneurs! 😰
```

### Solution Avec Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  inventory-db:
    image: postgres:15-alpine
    volumes:
      - inventory-db-data:/var/lib/postgresql/data
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    networks:
      - app-network

  billing-db:
    # ... configuration similaire

networks:
  app-network:

volumes:
  inventory-db-data:
  billing-db-data:
```

```bash
# Une seule commande pour tout démarrer! 🚀
docker-compose up -d
```

---

## Structure d'un fichier docker-compose.yml

### Format de Base

```yaml
version: '3.8'  # Version du format Docker Compose

services:        # Définition des conteneurs
  service1:
    # Configuration du service 1
  service2:
    # Configuration du service 2

networks:        # Définition des réseaux
  network1:
  network2:

volumes:         # Définition des volumes
  volume1:
  volume2:
```

### Version

```yaml
# Version recommandée (Docker Engine 19.03.0+)
version: '3.8'

# Autres versions courantes :
# '3.7' - Docker Engine 18.06.0+
# '3.9' - Docker Engine 19.03.0+ (dernière version 3.x)
```

---

## Services

### Définition d'un Service

Un **service** = un conteneur dans votre architecture.

```yaml
services:
  mon-service:
    image: python:3.11-alpine        # Utiliser une image existante
    # OU
    build:                           # Construire depuis un Dockerfile
      context: ./mon-app
      dockerfile: Dockerfile
    container_name: mon-conteneur    # Nom du conteneur
    ports:
      - "8080:8080"                  # Port mapping
    environment:                     # Variables d'environnement
      - DB_HOST=database
    env_file:                        # Fichier .env
      - .env
    volumes:                         # Montage de volumes
      - ./data:/app/data
    networks:                        # Réseaux
      - app-network
    depends_on:                      # Dépendances
      - database
    restart: on-failure              # Politique de redémarrage
    command: python app.py           # Commande de démarrage
    healthcheck:                     # Vérification de santé
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 3s
      retries: 3
```

### image vs build

```yaml
# Option 1 : Utiliser une image existante
services:
  database:
    image: postgres:15-alpine

# Option 2 : Construire depuis un Dockerfile
services:
  app:
    build:
      context: ./app              # Répertoire contenant le Dockerfile
      dockerfile: Dockerfile      # Nom du Dockerfile (optionnel)
      args:                       # Arguments de build
        - PYTHON_VERSION=3.11

# Option 3 : Image + rebuild possible
services:
  app:
    image: mon-app:latest         # Nom de l'image à créer
    build:
      context: ./app
```

### Ports

```yaml
services:
  app:
    ports:
      - "3000:3000"              # host:conteneur
      - "8080:80"                # Mapper le port 80 du conteneur sur 8080 de l'hôte
      - "127.0.0.1:5000:5000"    # Limiter à localhost
```

### Restart Policies

```yaml
services:
  app:
    restart: "no"           # Jamais redémarrer (défaut)
    # OU
    restart: always         # Toujours redémarrer
    # OU
    restart: on-failure     # Redémarrer si échec (exit code != 0)
    # OU
    restart: unless-stopped # Toujours, sauf si arrêt manuel
```

**Pour l'audit : utilisez `on-failure`** ✅

---

## Networks

### Réseau par Défaut

Docker Compose crée automatiquement un réseau bridge pour votre application :

```yaml
version: '3.8'
services:
  app1:
    image: nginx
  app2:
    image: nginx
# Un réseau "default" est créé automatiquement
# app1 et app2 peuvent communiquer via leurs noms
```

### Définir des Réseaux Personnalisés

```yaml
version: '3.8'

services:
  frontend:
    image: nginx
    networks:
      - frontend-network
  
  backend:
    image: python:3.11-alpine
    networks:
      - frontend-network
      - backend-network
  
  database:
    image: postgres:15-alpine
    networks:
      - backend-network      # Isolée du frontend!

networks:
  frontend-network:
    driver: bridge
  backend-network:
    driver: bridge
```

**Résultat :**
```
frontend ←→ backend ←→ database
            (frontend ne peut PAS accéder directement à database)
```

### Types de Réseaux

```yaml
networks:
  # Bridge (défaut) : conteneurs sur le même hôte
  app-network:
    driver: bridge
  
  # Host : utilise directement le réseau de l'hôte
  host-network:
    driver: host
  
  # None : aucun réseau
  no-network:
    driver: none
```

---

## Volumes

### Types de Volumes

```yaml
services:
  app:
    volumes:
      # 1. Volume nommé (géré par Docker)
      - db-data:/var/lib/postgresql/data
      
      # 2. Bind mount (dossier hôte → conteneur)
      - ./logs:/app/logs
      
      # 3. Volume anonyme
      - /app/cache

volumes:
  db-data:    # Déclaration du volume nommé
```

### Volume Nommé vs Bind Mount

| Type | Volume Nommé | Bind Mount |
|------|--------------|------------|
| **Syntaxe** | `volume-name:/path` | `./host-path:/path` |
| **Gestion** | Par Docker | Par l'utilisateur |
| **Emplacement** | `/var/lib/docker/volumes/` | Chemin spécifié |
| **Portable** | Oui | Non (dépend du chemin hôte) |
| **Cas d'usage** | Données de production | Développement, logs |

### Exemples

```yaml
version: '3.8'

services:
  database:
    image: postgres:15-alpine
    volumes:
      # Volume nommé pour la persistance des données
      - postgres-data:/var/lib/postgresql/data
      
      # Bind mount pour un script d'initialisation
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro  # :ro = read-only
  
  app:
    build: ./app
    volumes:
      # Bind mount pour le développement (hot reload)
      - ./app:/app
      
      # Volume nommé pour les logs
      - app-logs:/app/logs

volumes:
  postgres-data:
  app-logs:
```

---

## Variables d'Environnement

### Méthode 1 : Directement dans docker-compose.yml

```yaml
services:
  app:
    environment:
      - DB_HOST=database
      - DB_PORT=5432
      - DEBUG=true
```

### Méthode 2 : Fichier .env

```yaml
# docker-compose.yml
services:
  app:
    env_file:
      - .env
```

```bash
# .env
DB_HOST=database
DB_PORT=5432
DEBUG=true
```

### Méthode 3 : Variables dans docker-compose.yml depuis .env

```yaml
# docker-compose.yml
services:
  app:
    environment:
      - DB_HOST=${DB_HOST}
      - DB_PORT=${DB_PORT}
```

```bash
# .env
DB_HOST=database
DB_PORT=5432
```

### ⚠️ Sécurité : .gitignore

```gitignore
# .gitignore
.env
*.env
!.env.example
```

```bash
# .env.example (template à versionner)
DB_HOST=localhost
DB_PORT=5432
DB_USER=user
DB_PASSWORD=changeme
```

---

## Dépendances entre Services

### depends_on

```yaml
services:
  app:
    build: ./app
    depends_on:
      - database
      - redis
  
  database:
    image: postgres:15-alpine
  
  redis:
    image: redis:alpine
```

**⚠️ Attention :** `depends_on` attend que le conteneur démarre, **PAS** que le service soit prêt!

### Ordre de Démarrage

```
1. database et redis démarrent en premier
2. app démarre après que database et redis sont "started"
```

### depends_on avec condition (version 2.1 uniquement)

```yaml
# NE FONCTIONNE PAS en version 3.x !
version: '2.1'
services:
  app:
    depends_on:
      database:
        condition: service_healthy
  
  database:
    healthcheck:
      test: ["CMD", "pg_isready"]
```

### Solution pour la version 3.x : Script d'attente

```dockerfile
# Dans le Dockerfile de app
COPY wait-for-it.sh /wait-for-it.sh
CMD ["sh", "-c", "/wait-for-it.sh database:5432 -- python app.py"]
```

---

## Commandes Docker Compose

### Commandes Essentielles

```bash
# Démarrer tous les services
docker-compose up

# Démarrer en arrière-plan
docker-compose up -d

# Reconstruire les images avant de démarrer
docker-compose up --build

# Démarrer un service spécifique
docker-compose up app

# Arrêter tous les services
docker-compose down

# Arrêter et supprimer les volumes
docker-compose down -v

# Voir les services en cours
docker-compose ps

# Voir les logs
docker-compose logs

# Suivre les logs en temps réel
docker-compose logs -f

# Logs d'un service spécifique
docker-compose logs -f app

# Reconstruire un service
docker-compose build app

# Redémarrer un service
docker-compose restart app

# Arrêter un service
docker-compose stop app

# Exécuter une commande dans un service
docker-compose exec app sh

# Voir la configuration finale
docker-compose config

# Valider le fichier docker-compose.yml
docker-compose config --quiet
```

### Gestion des Ressources

```bash
# Voir l'utilisation des ressources
docker-compose stats

# Supprimer les conteneurs arrêtés
docker-compose rm

# Supprimer tout (conteneurs, réseaux, volumes)
docker-compose down --volumes --remove-orphans
```

---

## Exemple Complet

### Architecture play-with-containers

```yaml
version: '3.8'

services:
  # ==========================================
  # Base de données Inventory
  # ==========================================
  inventory-db:
    image: postgres:15-alpine
    container_name: inventory-database
    environment:
      POSTGRES_DB: ${INVENTORY_DB_NAME}
      POSTGRES_USER: ${INVENTORY_DB_USER}
      POSTGRES_PASSWORD: ${INVENTORY_DB_PASSWORD}
    volumes:
      - inventory-db-data:/var/lib/postgresql/data
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${INVENTORY_DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ==========================================
  # Application Inventory
  # ==========================================
  inventory-app:
    build:
      context: ./inventory-api
      dockerfile: Dockerfile
    image: inventory-app
    container_name: inventory-app
    environment:
      DB_HOST: inventory-db
      DB_PORT: 5432
      DB_NAME: ${INVENTORY_DB_NAME}
      DB_USER: ${INVENTORY_DB_USER}
      DB_PASSWORD: ${INVENTORY_DB_PASSWORD}
      HOST: 0.0.0.0
      PORT: 8080
    expose:
      - "8080"
    depends_on:
      - inventory-db
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/api/movies"]
      interval: 30s
      timeout: 3s
      retries: 3

  # ==========================================
  # Base de données Billing
  # ==========================================
  billing-db:
    image: postgres:15-alpine
    container_name: billing-database
    environment:
      POSTGRES_DB: ${BILLING_DB_NAME}
      POSTGRES_USER: ${BILLING_DB_USER}
      POSTGRES_PASSWORD: ${BILLING_DB_PASSWORD}
    volumes:
      - billing-db-data:/var/lib/postgresql/data
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${BILLING_DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ==========================================
  # Application Billing (Consumer RabbitMQ)
  # ==========================================
  billing-app:
    build:
      context: ./billing-api
      dockerfile: Dockerfile
    image: billing-app
    container_name: billing-app
    environment:
      HOST: rabbitmq
      DB_URL: postgresql://${BILLING_DB_USER}:${BILLING_DB_PASSWORD}@billing-db:5432/${BILLING_DB_NAME}
    expose:
      - "8080"
    depends_on:
      - billing-db
      - rabbitmq
    networks:
      - backend-network
    restart: on-failure

  # ==========================================
  # RabbitMQ
  # ==========================================
  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    container_name: RabbitMQ
    environment:
      RABBITMQ_DEFAULT_USER: ${RABBITMQ_USER}
      RABBITMQ_DEFAULT_PASS: ${RABBITMQ_PASSWORD}
    expose:
      - "5672"
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 30s
      timeout: 10s
      retries: 5

  # ==========================================
  # API Gateway
  # ==========================================
  api-gateway:
    build:
      context: ./api-gateway
      dockerfile: Dockerfile
    image: api-gateway-app
    container_name: api-gateway-app
    environment:
      INVENTORY_SERVICE_URL: http://inventory-app:8080
      RABBITMQ_HOST: rabbitmq
      RABBITMQ_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
    ports:
      - "3000:3000"
    volumes:
      - api-gateway-logs:/app/logs
    depends_on:
      - inventory-app
      - rabbitmq
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
      interval: 30s
      timeout: 3s
      retries: 3

# ==========================================
# Réseaux
# ==========================================
networks:
  backend-network:
    driver: bridge

# ==========================================
# Volumes
# ==========================================
volumes:
  inventory-db-data:
  billing-db-data:
  api-gateway-logs:
```

### Fichier .env

```bash
# Base de données Inventory
INVENTORY_DB_NAME=movies_db
INVENTORY_DB_USER=inventory_user
INVENTORY_DB_PASSWORD=inventoryPass

# Base de données Billing
BILLING_DB_NAME=billing_db
BILLING_DB_USER=billing_user
BILLING_DB_PASSWORD=billingPass

# RabbitMQ
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest
```

---

## 🎯 Points Clés pour l'Audit

> **L'infrastructure démarre-t-elle correctement avec `docker-compose up` ?**

Assurez-vous que :
- Tous les services démarrent sans erreur
- Les healthchecks passent au vert
- Les dépendances sont respectées

---

> **Tous les services sont-ils configurés avec `restart: on-failure` ?**

```bash
# Vérifier la politique de redémarrage
docker inspect -f "{{ .HostConfig.RestartPolicy }}" <container-name>
# Résultat attendu : {on-failure 0}
```

---

## 📚 Ressources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Compose file version 3 reference](https://docs.docker.com/compose/compose-file/compose-file-v3/)

---

*Prochain chapitre : [04-DOCKER-NETWORK.md](./04-DOCKER-NETWORK.md) - Réseaux Docker : Communication Inter-Conteneurs*
