# 📦 Dockerfile : Bonnes Pratiques et Optimisation

## Table des Matières
1. [Qu'est-ce qu'un Dockerfile ?](#quest-ce-quun-dockerfile-)
2. [Instructions Dockerfile](#instructions-dockerfile)
3. [Comprendre les Layers](#comprendre-les-layers)
4. [Multi-Stage Builds](#multi-stage-builds)
5. [Optimisation des Images](#optimisation-des-images)
6. [Alpine vs Debian](#alpine-vs-debian)
7. [Bonnes Pratiques](#bonnes-pratiques)
8. [Exemples Concrets](#exemples-concrets)

---

## Qu'est-ce qu'un Dockerfile ?

### Définition
Un **Dockerfile** est un fichier texte qui contient toutes les instructions nécessaires pour construire une image Docker. C'est comme une "recette" qui décrit étape par étape comment créer l'environnement de votre application.

### Syntaxe de Base
```dockerfile
# Commentaire
INSTRUCTION arguments
```

### Exemple Simple
```dockerfile
# Image de base
FROM python:3.11-alpine

# Répertoire de travail
WORKDIR /app

# Copier les dépendances
COPY requirements.txt .

# Installer les dépendances
RUN pip install -r requirements.txt

# Copier le code source
COPY . .

# Port exposé
EXPOSE 8080

# Commande de démarrage
CMD ["python", "run.py"]
```

---

## Instructions Dockerfile

### Instructions Principales

| Instruction | Description | Exemple |
|-------------|-------------|---------|
| `FROM` | Image de base | `FROM python:3.11-alpine` |
| `WORKDIR` | Définit le répertoire de travail | `WORKDIR /app` |
| `COPY` | Copie des fichiers locaux vers l'image | `COPY . .` |
| `ADD` | Comme COPY + extraction archives + URLs | `ADD app.tar.gz /app` |
| `RUN` | Exécute une commande pendant le build | `RUN pip install flask` |
| `CMD` | Commande par défaut au démarrage | `CMD ["python", "app.py"]` |
| `ENTRYPOINT` | Point d'entrée du conteneur | `ENTRYPOINT ["python"]` |
| `ENV` | Définit une variable d'environnement | `ENV PORT=8080` |
| `ARG` | Argument de build | `ARG VERSION=1.0` |
| `EXPOSE` | Documente le port exposé | `EXPOSE 8080` |
| `VOLUME` | Crée un point de montage | `VOLUME /data` |
| `USER` | Définit l'utilisateur | `USER appuser` |
| `HEALTHCHECK` | Vérifie la santé du conteneur | `HEALTHCHECK CMD curl...` |
| `LABEL` | Ajoute des métadonnées | `LABEL version="1.0"` |

### FROM - Image de Base

```dockerfile
# ❌ Mauvaise pratique : version "latest"
FROM python:latest

# ✅ Bonne pratique : version spécifique
FROM python:3.11-alpine3.18

# Formats courants :
# python:3.11          → Debian avec Python 3.11
# python:3.11-slim     → Debian minimal
# python:3.11-alpine   → Alpine Linux (très léger)
# python:3.11-bookworm → Debian Bookworm spécifique
```

### RUN - Exécuter des Commandes

```dockerfile
# ❌ Plusieurs RUN = plusieurs layers
RUN apt-get update
RUN apt-get install -y curl
RUN apt-get install -y vim
RUN apt-get clean

# ✅ Un seul RUN = une seule layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        vim && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
```

### COPY vs ADD

```dockerfile
# COPY : Simple copie de fichiers
COPY requirements.txt /app/
COPY src/ /app/src/

# ADD : Fonctionnalités supplémentaires
ADD https://example.com/file.tar.gz /app/  # Télécharge depuis URL
ADD archive.tar.gz /app/                     # Extrait automatiquement

# ✅ Recommandation : Préférez COPY (plus explicite)
# Utilisez ADD uniquement pour extraire des archives
```

### CMD vs ENTRYPOINT

```dockerfile
# CMD : Commande par défaut (peut être remplacée)
CMD ["python", "app.py"]
# docker run mon-image                  → python app.py
# docker run mon-image python test.py   → python test.py (CMD remplacé)

# ENTRYPOINT : Point d'entrée fixe
ENTRYPOINT ["python"]
CMD ["app.py"]
# docker run mon-image                  → python app.py
# docker run mon-image test.py          → python test.py

# Combinaison ENTRYPOINT + CMD
ENTRYPOINT ["python"]
CMD ["--help"]
# docker run mon-image            → python --help
# docker run mon-image app.py     → python app.py
```

### ENV vs ARG

```dockerfile
# ARG : Variable disponible UNIQUEMENT pendant le build
ARG PYTHON_VERSION=3.11
FROM python:${PYTHON_VERSION}

# ENV : Variable disponible pendant le build ET à l'exécution
ENV APP_ENV=production
ENV PORT=8080

# Utilisation
RUN echo "Environment: $APP_ENV"  # Fonctionne
CMD echo "Port: $PORT"            # Fonctionne aussi
```

### HEALTHCHECK - Vérification de Santé

```dockerfile
# Vérification simple avec curl
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Options :
# --interval=30s   : Vérifier toutes les 30 secondes
# --timeout=3s     : Timeout de 3 secondes
# --start-period=5s: Attendre 5s avant de commencer les checks
# --retries=3      : Nombre d'échecs avant "unhealthy"
```

---

## Comprendre les Layers

### Concept des Layers (Couches)

Chaque instruction Dockerfile crée une nouvelle **layer**. Les layers sont empilées et mises en cache.

```
Image finale
┌─────────────────────────────┐
│ Layer 5: CMD python app.py  │  ← 0 KB (métadonnée)
├─────────────────────────────┤
│ Layer 4: COPY . .           │  ← 50 KB (votre code)
├─────────────────────────────┤
│ Layer 3: RUN pip install    │  ← 100 MB (dépendances)
├─────────────────────────────┤
│ Layer 2: COPY requirements  │  ← 1 KB
├─────────────────────────────┤
│ Layer 1: FROM python:alpine │  ← 50 MB (image de base)
└─────────────────────────────┘
```

### Système de Cache Docker

Docker met en cache les layers. Si une layer n'a pas changé, elle est réutilisée.

```dockerfile
# ❌ Mauvais ordre : cache invalidé à chaque changement de code
FROM python:3.11-alpine
COPY . .                          # ← Copie tout d'abord
RUN pip install -r requirements.txt  # Cache invalidé si code change!

# ✅ Bon ordre : cache préservé pour les dépendances
FROM python:3.11-alpine
COPY requirements.txt .           # ← Copie d'abord les dépendances
RUN pip install -r requirements.txt  # Cache utilisé si requirements identique
COPY . .                          # ← Puis le code (change souvent)
```

---

## Multi-Stage Builds

### Concept

Le **Multi-Stage Build** permet d'utiliser plusieurs `FROM` dans un seul Dockerfile. Cela permet de :
- Séparer l'environnement de build de l'environnement d'exécution
- Réduire drastiquement la taille de l'image finale
- Éviter d'inclure les outils de build dans l'image finale

### Exemple Sans Multi-Stage (Mauvais)

```dockerfile
# Image unique avec tout
FROM python:3.11
WORKDIR /app
RUN apt-get update && apt-get install -y gcc python3-dev
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "app.py"]
# Résultat : Image de ~1 Go avec gcc et outils de dev inclus!
```

### Exemple Avec Multi-Stage (Bon)

```dockerfile
# ===============================
# Stage 1: Builder (construction)
# ===============================
FROM python:3.11-alpine AS builder

WORKDIR /app

# Installer les outils de compilation (nécessaires pour certains packages)
RUN apk add --no-cache gcc musl-dev libffi-dev

# Créer un environnement virtuel
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ===============================
# Stage 2: Runtime (exécution)
# ===============================
FROM python:3.11-alpine AS runtime

WORKDIR /app

# Copier UNIQUEMENT l'environnement virtuel du builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copier le code source
COPY . .

# Utilisateur non-root
RUN adduser -D appuser
USER appuser

EXPOSE 8080
CMD ["python", "app.py"]

# Résultat : Image de ~150 Mo sans gcc ni outils de dev!
```

### Visualisation Multi-Stage

```
┌──────────────────────────────────────────────────────────────┐
│                    Stage 1: builder                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  FROM python:3.11-alpine                                │ │
│  │  + gcc, musl-dev (outils de compilation)               │ │
│  │  + pip install requirements.txt                         │ │
│  │  → /opt/venv contient les packages installés           │ │
│  └─────────────────────────────────────────────────────────┘ │
│                            │                                  │
│                    COPY --from=builder                        │
│                            ↓                                  │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Stage 2: runtime                                       │ │
│  │  FROM python:3.11-alpine (image fraîche!)              │ │
│  │  + /opt/venv (copié du builder)                        │ │
│  │  + code source                                          │ │
│  │  → PAS de gcc, PAS d'outils de dev = image légère!     │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

---

## Optimisation des Images

### 1. Choisir une Image de Base Légère

```dockerfile
# Comparaison des tailles d'images Python
python:3.11         # ~1 Go
python:3.11-slim    # ~150 Mo
python:3.11-alpine  # ~50 Mo
```

### 2. Minimiser le Nombre de Layers

```dockerfile
# ❌ Mauvais : 4 layers
RUN apt-get update
RUN apt-get install -y curl
RUN apt-get install -y wget
RUN rm -rf /var/lib/apt/lists/*

# ✅ Bon : 1 layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl wget && \
    rm -rf /var/lib/apt/lists/*
```

### 3. Nettoyer dans la Même Layer

```dockerfile
# ❌ Mauvais : le cache APT reste dans la layer
RUN apt-get update && apt-get install -y curl
RUN rm -rf /var/lib/apt/lists/*  # Layer séparée, ne réduit pas la taille!

# ✅ Bon : nettoyage dans la même layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*
```

### 4. Utiliser .dockerignore

Créez un fichier `.dockerignore` à la racine :

```dockerignore
# Environnements virtuels
venv/
*-env/
__pycache__/
*.pyc

# Git
.git/
.gitignore

# IDE
.vscode/
.idea/

# Docker
Dockerfile
docker-compose.yml
.dockerignore

# Documentation
docs/
*.md
!README.md

# Tests
tests/
*.test.py

# Fichiers sensibles
.env
*.pem
*.key
```

### 5. Utiliser --no-cache-dir avec pip

```dockerfile
# ❌ Garde le cache pip (inutile dans l'image)
RUN pip install -r requirements.txt

# ✅ Sans cache
RUN pip install --no-cache-dir -r requirements.txt
```

---

## Alpine vs Debian

### Comparaison

| Critère | Alpine | Debian (slim) |
|---------|--------|---------------|
| **Taille de base** | ~5 Mo | ~80 Mo |
| **Bibliothèque C** | musl libc | glibc |
| **Gestionnaire** | apk | apt |
| **Compatibilité** | Peut avoir des problèmes | Excellente |
| **Sécurité** | Surface d'attaque réduite | Plus de packages |

### Alpine - Avantages et Inconvénients

```dockerfile
# Alpine : très légère mais quelques pièges
FROM python:3.11-alpine

# ⚠️ Certains packages Python nécessitent des compilateurs
# Packages comme psycopg2, numpy, pandas nécessitent gcc
RUN apk add --no-cache \
    gcc \
    musl-dev \
    postgresql-dev  # Pour psycopg2
```

**Avantages Alpine :**
- Très légère
- Moins de vulnérabilités potentielles
- Démarrage plus rapide

**Inconvénients Alpine :**
- musl libc peut causer des incompatibilités
- Compilation de certains packages plus complexe
- Moins de documentation/support communautaire

### Debian Slim - Alternative Équilibrée

```dockerfile
# Debian slim : bon compromis taille/compatibilité
FROM python:3.11-slim-bookworm

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libpq-dev && \
    rm -rf /var/lib/apt/lists/*
```

### Recommandation pour ce Projet

Pour **play-with-containers**, je recommande **Alpine** car :
- Les applications Flask/Python simples fonctionnent bien
- psycopg2-binary (pas besoin de compiler)
- Taille d'image optimale
- Exigé par le sujet (Alpine ou Debian)

---

## Bonnes Pratiques

### Checklist Dockerfile

- [ ] Version spécifique de l'image de base (pas `latest`)
- [ ] Utilisateur non-root pour l'exécution
- [ ] Ordre des instructions optimisé pour le cache
- [ ] Layers minimisées et nettoyées
- [ ] Multi-stage build si nécessaire
- [ ] .dockerignore configuré
- [ ] HEALTHCHECK défini
- [ ] Variables sensibles via ENV/ARG, pas en dur
- [ ] EXPOSE pour documenter les ports

### Template Dockerfile Python Optimisé

```dockerfile
# ============================================
# Dockerfile optimisé pour application Python
# ============================================

# Stage 1: Builder
FROM python:3.11-alpine3.18 AS builder

WORKDIR /app

# Installer les dépendances de compilation si nécessaire
RUN apk add --no-cache \
    gcc \
    musl-dev \
    libffi-dev \
    postgresql-dev

# Créer environnement virtuel
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copier et installer les dépendances (cache optimisé)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-alpine3.18 AS runtime

# Labels (métadonnées)
LABEL maintainer="votre-email@example.com"
LABEL version="1.0"
LABEL description="Application Python"

WORKDIR /app

# Installer uniquement les libs runtime nécessaires
RUN apk add --no-cache libpq

# Copier l'environnement virtuel du builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Créer utilisateur non-root
RUN addgroup -g 1000 appgroup && \
    adduser -u 1000 -G appgroup -D appuser

# Copier le code source
COPY --chown=appuser:appgroup . .

# Changer vers utilisateur non-root
USER appuser

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Port exposé
EXPOSE 8080

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:8080/health || exit 1

# Commande de démarrage
CMD ["python", "run.py"]
```

---

## Exemples Concrets

### Dockerfile pour inventory-app (Flask)

```dockerfile
# Stage Builder
FROM python:3.11-alpine3.18 AS builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev libffi-dev postgresql-dev

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage Runtime
FROM python:3.11-alpine3.18

WORKDIR /app

RUN apk add --no-cache libpq curl

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN adduser -D appuser
USER appuser

COPY --chown=appuser . .

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s \
    CMD curl -f http://localhost:8080/api/movies || exit 1

CMD ["python", "run.py"]
```

### Dockerfile pour billing-app (Consumer RabbitMQ)

```dockerfile
FROM python:3.11-alpine3.18 AS builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev postgresql-dev

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirement.txt .
RUN pip install --no-cache-dir -r requirement.txt

FROM python:3.11-alpine3.18

WORKDIR /app

RUN apk add --no-cache libpq

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN adduser -D appuser
USER appuser

COPY --chown=appuser . .

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

CMD ["python", "run.py"]
```

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce qu'un Dockerfile ?**

**Réponse :**
Un Dockerfile est un fichier texte contenant les instructions pour construire une image Docker. Il définit l'image de base, les dépendances à installer, les fichiers à copier, et la commande de démarrage.

---

> **Question : Expliquez les instructions utilisées dans le Dockerfile.**

**Réponse :**
- `FROM` : Définit l'image de base
- `WORKDIR` : Définit le répertoire de travail
- `COPY` : Copie des fichiers dans l'image
- `RUN` : Exécute des commandes pendant la construction
- `ENV` : Définit des variables d'environnement
- `EXPOSE` : Documente le port utilisé
- `CMD` : Commande exécutée au démarrage du conteneur
- `USER` : Définit l'utilisateur d'exécution

---

## 📚 Ressources

- [Dockerfile Reference](https://docs.docker.com/engine/reference/dockerfile/)
- [Best practices for writing Dockerfiles](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)

---

*Prochain chapitre : [03-DOCKER-COMPOSE.md](./03-DOCKER-COMPOSE.md) - Docker Compose : Orchestration Multi-Conteneurs*
