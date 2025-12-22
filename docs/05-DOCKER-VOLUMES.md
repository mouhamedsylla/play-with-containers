# 💾 Volumes Docker : Persistance des Données

## Table des Matières
1. [Qu'est-ce qu'un volume Docker ?](#quest-ce-quun-volume-docker-)
2. [Pourquoi utiliser les volumes ?](#pourquoi-utiliser-les-volumes-)
3. [Types de montage](#types-de-montage)
4. [Volumes nommés](#volumes-nommés)
5. [Bind mounts](#bind-mounts)
6. [tmpfs mounts](#tmpfs-mounts)
7. [Commandes volumes](#commandes-volumes)
8. [Cas pratique : play-with-containers](#cas-pratique--play-with-containers)

---

## Qu'est-ce qu'un volume Docker ?

### Définition
Un **volume Docker** est un mécanisme de persistance des données géré par Docker. Il permet de stocker des données **en dehors du système de fichiers du conteneur**, garantissant que les données survivent à la suppression du conteneur.

### Problème sans volumes

```
┌─────────────────────────┐
│     Conteneur            │
│  ┌─────────────────┐    │
│  │  PostgreSQL     │    │
│  │  /var/lib/data  │    │
│  └─────────────────┘    │
└─────────────────────────┘
         │
         │ docker rm container
         ▼
     ❌ DONNÉES PERDUES!
```

### Solution avec volumes

```
┌─────────────────────────┐         ┌──────────────┐
│     Conteneur            │         │    Volume    │
│  ┌─────────────────┐    │         │   (Docker)   │
│  │  PostgreSQL     │◄───┼────────►│              │
│  │  /var/lib/data  │    │         │  Données DB  │
│  └─────────────────┘    │         │              │
└─────────────────────────┘         └──────────────┘
         │                                  │
         │ docker rm container              │
         ▼                                  │
     ❌ Conteneur supprimé            ✅ Données conservées!
```

---

## Pourquoi utiliser les volumes ?

| Avantage | Description |
|----------|-------------|
| 🔄 **Persistance** | Les données survivent à la suppression du conteneur |
| 🚀 **Performance** | Meilleure performance que bind mounts |
| 📦 **Portabilité** | Indépendants du système de fichiers de l'hôte |
| 🔐 **Isolation** | Gérés par Docker, pas par l'utilisateur |
| 📤 **Backup facile** | `docker volume` pour sauvegarder/restaurer |
| 🔧 **Partage** | Plusieurs conteneurs peuvent utiliser le même volume |

---

## Types de montage

Docker propose **3 types de montage** :

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Host                              │
│                                                              │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │   Volume     │   │  Bind Mount  │   │    tmpfs     │    │
│  │   (géré      │   │  (dossier    │   │  (mémoire    │    │
│  │   Docker)    │   │   hôte)      │   │    RAM)      │    │
│  └──────┬───────┘   └──────┬───────┘   └──────┬───────┘    │
│         │                  │                  │             │
│  /var/lib/docker/    /home/user/           (RAM)            │
│  volumes/            project/                               │
│         │                  │                  │             │
│         ▼                  ▼                  ▼             │
│  ┌──────────────────────────────────────────────────┐       │
│  │              Conteneur                            │       │
│  │   /app/data    /app/src    /tmp/cache            │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

### Comparaison

| Type | Géré par | Emplacement | Performance | Portabilité | Cas d'usage |
|------|----------|-------------|-------------|-------------|-------------|
| **Volume** | Docker | `/var/lib/docker/volumes/` | ⭐⭐⭐ | ⭐⭐⭐ | Production, données DB |
| **Bind mount** | Utilisateur | Chemin choisi | ⭐⭐ | ⭐ | Développement, config |
| **tmpfs** | Docker | RAM | ⭐⭐⭐ | ⭐⭐⭐ | Cache temporaire |

---

## Volumes nommés

### Création et utilisation

```yaml
# docker-compose.yml
version: '3.8'

services:
  database:
    image: postgres:15-alpine
    volumes:
      - postgres-data:/var/lib/postgresql/data
      # Format: volume-name:container-path

volumes:
  postgres-data:    # Déclaration du volume
```

### Avantages

- ✅ **Géré par Docker** : pas besoin de créer manuellement
- ✅ **Portable** : fonctionne partout (Linux, macOS, Windows)
- ✅ **Performance** : optimisé par Docker
- ✅ **Backup facile** : `docker volume` pour sauvegarder

### Où sont stockés les volumes ?

```bash
# Linux
/var/lib/docker/volumes/<volume-name>/_data

# macOS (via VM Docker Desktop)
~/Library/Containers/com.docker.docker/Data/vms/0/

# Windows
C:\ProgramData\Docker\volumes\
```

### Inspecter un volume

```bash
# Créer et démarrer les services
docker-compose up -d

# Lister les volumes
docker volume ls
# DRIVER    VOLUME NAME
# local     play-with-containers_postgres-data

# Inspecter le volume
docker volume inspect play-with-containers_postgres-data
# [
#     {
#         "CreatedAt": "2025-12-16T10:30:00Z",
#         "Driver": "local",
#         "Mountpoint": "/var/lib/docker/volumes/play-with-containers_postgres-data/_data",
#         "Name": "play-with-containers_postgres-data",
#         "Scope": "local"
#     }
# ]
```

---

## Bind mounts

### Concept

Un **bind mount** lie un dossier de l'hôte à un dossier du conteneur.

```
┌────────────────────────────────────────┐
│          Docker Host                   │
│  /home/user/project/logs/              │
│         │                              │
│         │ Bind mount                   │
│         ▼                              │
│  ┌─────────────────┐                  │
│  │   Conteneur     │                  │
│  │   /app/logs/    │                  │
│  └─────────────────┘                  │
└────────────────────────────────────────┘

Modification dans le conteneur = modification sur l'hôte!
```

### Utilisation

```yaml
# docker-compose.yml
services:
  app:
    image: mon-app
    volumes:
      # Bind mount : chemin relatif ou absolu
      - ./logs:/app/logs
      - ./config.yml:/app/config.yml:ro  # :ro = read-only
```

### Avantages et inconvénients

**✅ Avantages :**
- Accès direct aux fichiers sur l'hôte
- Idéal pour le développement (hot reload)
- Partage de configuration

**❌ Inconvénients :**
- Dépend du chemin de l'hôte (moins portable)
- Performance moindre (surtout sur macOS/Windows)
- Risque de conflit de permissions

### Cas d'usage

```yaml
services:
  # Développement : hot reload du code
  dev-app:
    volumes:
      - ./src:/app/src      # Code source
      - ./tests:/app/tests  # Tests

  # Logs : accès direct depuis l'hôte
  api-gateway:
    volumes:
      - ./logs:/app/logs

  # Configuration : fichier de config externe
  nginx:
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
```

---

## tmpfs mounts

### Concept

Un **tmpfs mount** stocke les données **en mémoire RAM**, pas sur le disque.

```
┌────────────────────────────────────────┐
│          Docker Host                   │
│  ┌──────────────────────┐              │
│  │      RAM (tmpfs)     │              │
│  │   /tmp/cache-data    │              │
│  └──────────┬───────────┘              │
│             │                          │
│             ▼                          │
│  ┌─────────────────┐                  │
│  │   Conteneur     │                  │
│  │   /tmp/cache    │                  │
│  └─────────────────┘                  │
└────────────────────────────────────────┘

Données perdues à l'arrêt du conteneur
Mais très rapide! ⚡
```

### Utilisation

```yaml
# docker-compose.yml
services:
  app:
    image: mon-app
    tmpfs:
      - /tmp/cache
      - /app/temp-data
```

```bash
# Avec docker run
docker run --tmpfs /tmp/cache:size=100m,mode=1777 mon-app
```

### Cas d'usage

- 🚀 Cache temporaire haute performance
- 🔐 Données sensibles (mots de passe, tokens) qui ne doivent pas toucher le disque
- 📝 Fichiers temporaires de traitement

---

## Commandes volumes

### Gestion manuelle des volumes

```bash
# Créer un volume
docker volume create mon-volume

# Lister les volumes
docker volume ls

# Inspecter un volume
docker volume inspect mon-volume

# Supprimer un volume
docker volume rm mon-volume

# Supprimer les volumes non utilisés
docker volume prune

# Supprimer TOUS les volumes
docker volume prune -a
```

### Utiliser un volume avec docker run

```bash
# Volume nommé
docker run -d \
  --name my-postgres \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:15-alpine

# Bind mount
docker run -d \
  --name my-app \
  -v $(pwd)/logs:/app/logs \
  my-app:latest

# tmpfs
docker run -d \
  --name my-cache \
  --tmpfs /tmp/cache \
  redis:alpine
```

### Backup et restore

```bash
# Backup d'un volume
docker run --rm \
  -v postgres-data:/data \
  -v $(pwd):/backup \
  alpine \
  tar czf /backup/postgres-backup.tar.gz -C /data .

# Restore d'un volume
docker run --rm \
  -v postgres-data:/data \
  -v $(pwd):/backup \
  alpine \
  tar xzf /backup/postgres-backup.tar.gz -C /data
```

### Copier des données vers/depuis un volume

```bash
# Copier depuis l'hôte vers un volume
docker run --rm \
  -v mon-volume:/target \
  -v $(pwd):/source \
  alpine \
  cp -r /source/data /target/

# Copier depuis un volume vers l'hôte
docker run --rm \
  -v mon-volume:/source \
  -v $(pwd):/target \
  alpine \
  cp -r /source /target/backup
```

---

## Cas pratique : play-with-containers

### Volumes requis par l'audit

```yaml
version: '3.8'

services:
  # ==========================================
  # Inventory Database
  # ==========================================
  inventory-db:
    image: postgres:15-alpine
    volumes:
      - inventory-db-data:/var/lib/postgresql/data
      # ↑ Persistance des données de la base

  # ==========================================
  # Billing Database
  # ==========================================
  billing-db:
    image: postgres:15-alpine
    volumes:
      - billing-db-data:/var/lib/postgresql/data
      # ↑ Persistance des données de la base

  # ==========================================
  # API Gateway
  # ==========================================
  api-gateway:
    build: ./api-gateway
    volumes:
      - api-gateway-logs:/app/logs
      # ↑ Logs de l'API Gateway

# ==========================================
# Déclaration des volumes
# ==========================================
volumes:
  inventory-db-data:
  billing-db-data:
  api-gateway-logs:
```

### Vérification des volumes

```bash
# Démarrer l'infrastructure
docker-compose up -d

# Lister les volumes créés
docker volume ls
# DRIVER    VOLUME NAME
# local     play-with-containers_inventory-db-data
# local     play-with-containers_billing-db-data
# local     play-with-containers_api-gateway-logs

# Inspecter un volume spécifique
docker volume inspect play-with-containers_inventory-db-data

# Vérifier que les données sont présentes
docker exec inventory-database ls -lah /var/lib/postgresql/data
```

### Test de persistance

```bash
# 1. Créer des données
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Movie","description":"Test"}'

# 2. Vérifier que les données existent
curl http://localhost:3000/api/movies

# 3. Supprimer UNIQUEMENT les conteneurs (pas les volumes)
docker-compose down

# 4. Redémarrer
docker-compose up -d

# 5. Vérifier que les données sont toujours là
curl http://localhost:3000/api/movies
# ✅ Les données sont conservées!

# 6. Supprimer tout (conteneurs + volumes)
docker-compose down -v
# ⚠️ Les données sont perdues!
```

### Volumes pour le développement

```yaml
# docker-compose.dev.yml (optionnel)
version: '3.8'

services:
  inventory-app:
    build: ./inventory-api
    volumes:
      # Hot reload : modification du code en temps réel
      - ./inventory-api:/app
      # Mais exclure l'environnement virtuel
      - /app/inventory-env
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
```

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce qu'un volume Docker ?**

**Réponse :**
Un volume Docker est un mécanisme de persistance des données géré par Docker. Il permet de stocker des données en dehors du système de fichiers du conteneur, garantissant qu'elles survivent à la suppression du conteneur.

---

> **Question : Pourquoi utilise-t-on les volumes Docker ?**

**Réponse :**
Les volumes Docker sont utilisés pour :
- **Persistance** : Conserver les données après la suppression du conteneur
- **Partage** : Partager des données entre plusieurs conteneurs
- **Performance** : Meilleure performance que les bind mounts
- **Portabilité** : Indépendants du système de fichiers de l'hôte

---

> **Question : Les volumes ont-ils la bonne configuration ?**

**Vérification attendue :**
```bash
# Lister les volumes
docker volume ls

# Vérifier que ces 3 volumes existent :
# - inventory-database (ou inventory-db-data)
# - billing-database (ou billing-db-data)
# - api-gateway-app (ou api-gateway-logs)

# Vérifier le contenu
docker volume inspect <volume-name>
```

---

## 📊 Résumé des Types de Montage

| Critère | Volume nommé | Bind mount | tmpfs |
|---------|--------------|------------|-------|
| **Syntaxe** | `volume:/path` | `./host:/path` | `tmpfs: /path` |
| **Gestion** | Docker | Utilisateur | Docker |
| **Performance** | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| **Portabilité** | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ |
| **Persistance** | ✅ Oui | ✅ Oui | ❌ Non (RAM) |
| **Cas d'usage** | Prod, DB | Dev, config | Cache, temp |

---

## 🛠️ Bonnes Pratiques

### ✅ À FAIRE

```yaml
# Volumes nommés pour les données critiques
volumes:
  - postgres-data:/var/lib/postgresql/data

# Read-only pour les fichiers de config
volumes:
  - ./config.yml:/app/config.yml:ro

# tmpfs pour les données sensibles éphémères
tmpfs:
  - /tmp/secrets
```

### ❌ À ÉVITER

```yaml
# ❌ Bind mount pour les données de production
volumes:
  - /home/user/db-data:/var/lib/postgresql/data

# ❌ Volumes sans déclaration explicite
volumes:
  - my-volume:/data
# (sans la section "volumes:" en bas)

# ❌ Chemins absolus dans docker-compose.yml
volumes:
  - /Users/macbook/project:/app
# Préférez : ./project:/app
```

---

## 📚 Ressources

- [Docker Volumes Documentation](https://docs.docker.com/storage/volumes/)
- [Use volumes](https://docs.docker.com/storage/volumes/)
- [Manage data in Docker](https://docs.docker.com/storage/)

---

*Prochain chapitre : [06-MICROSERVICES.md](./06-MICROSERVICES.md) - Architecture Microservices*
