# 🔐 Sécurité et Bonnes Pratiques

## Table des Matières
1. [Gestion des Secrets](#gestion-des-secrets)
2. [Utilisateur Non-Root](#utilisateur-non-root)
3. [Images de Base Sécurisées](#images-de-base-sécurisées)
4. [Volumes et Permissions](#volumes-et-permissions)
5. [Réseau et Isolation](#réseau-et-isolation)
6. [Health Checks](#health-checks)
7. [Restart Policies](#restart-policies)
8. [Checklist Audit](#checklist-audit)

---

## Gestion des Secrets

### ❌ MAUVAISES PRATIQUES

```yaml
# ❌ NE JAMAIS FAIRE : Credentials en dur dans docker-compose.yml
services:
  database:
    environment:
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: SuperSecret123!  # ← DANGEREUX!

# ❌ NE JAMAIS FAIRE : Credentials dans le Dockerfile
FROM postgres:15-alpine
ENV POSTGRES_PASSWORD=MyPassword123  # ← DANGEREUX!

# ❌ NE JAMAIS FAIRE : Credentials versionnés dans Git
# .env (versionné)
DB_PASSWORD=admin123  # ← Tout le monde peut voir!
```

### ✅ BONNES PRATIQUES

#### 1. Utiliser un fichier .env (NON versionné)

```bash
# .env (ajouté à .gitignore)
DB_USER=inventory_user
DB_PASSWORD=SecurePassword123!
DB_NAME=movies_db
```

```yaml
# docker-compose.yml
services:
  database:
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
```

#### 2. Créer un template .env.example

```bash
# .env.example (versionné)
DB_USER=your_db_user
DB_PASSWORD=changeme
DB_NAME=your_db_name
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=changeme
```

#### 3. Ajouter .env au .gitignore

```gitignore
# .gitignore
.env
*.env
!.env.example

# Environnements virtuels
*-env/
venv/
__pycache__/

# Credentials
*.pem
*.key
*.crt
credentials.json

# Logs
*.log
logs/
```

#### 4. Vérification avant commit

```bash
# Vérifier qu'aucun fichier sensible n'est versionné
git status

# Rechercher des patterns de credentials
grep -r "password\|secret\|key" --include="*.yml" --include="*.yaml"

# Vérifier le .gitignore
cat .gitignore | grep -E "\.env|credentials|\.pem"
```

---

## Utilisateur Non-Root

### Pourquoi ?

**Exécuter en tant que root = risque de sécurité majeur !**

```
┌────────────────────────────────────────────┐
│  Conteneur exécuté en root                │
│  ┌──────────────────────────────────┐    │
│  │  Si compromis, attaquant a      │    │
│  │  accès root au conteneur!       │    │
│  └──────────────────────────────────┘    │
└────────────────────────────────────────────┘
              │
              │ Possible escalation vers l'hôte!
              ▼
┌────────────────────────────────────────────┐
│         Docker Host (root)                 │
└────────────────────────────────────────────┘
```

### ✅ Solution : Utilisateur non-root

```dockerfile
# Créer un utilisateur avec UID/GID spécifiques
RUN addgroup -g 1000 appgroup && \
    adduser -u 1000 -G appgroup -D appuser

# Changer la propriété des fichiers
COPY --chown=appuser:appgroup . .

# Basculer vers l'utilisateur non-root
USER appuser

# Toutes les commandes suivantes s'exécutent en tant qu'appuser
CMD ["python", "run.py"]
```

### Vérification

```bash
# Vérifier l'utilisateur d'un conteneur
docker exec inventory-app whoami
# Résultat attendu : appuser (pas root!)

# Vérifier l'UID
docker exec inventory-app id
# uid=1000(appuser) gid=1000(appgroup)
```

---

## Images de Base Sécurisées

### Versions Spécifiques

```dockerfile
# ❌ MAUVAIS : Version latest (non déterministe)
FROM python:latest

# ✅ BON : Version spécifique
FROM python:3.11-alpine3.18

# ✅ BON : Version avec hash SHA256 (maximum de sécurité)
FROM python:3.11-alpine3.18@sha256:abc123...
```

### Alpine vs Debian

```dockerfile
# Alpine : Surface d'attaque minimale
FROM python:3.11-alpine3.18
# Avantages :
# - Très léger (~5 Mo base)
# - Moins de packages = moins de vulnérabilités
# - musl libc (plus sécurisé que glibc)

# Debian Slim : Compromis
FROM python:3.11-slim-bookworm
# Avantages :
# - Plus léger que Debian full
# - Meilleure compatibilité
# - glibc (standard)
```

### Scan de Vulnérabilités

```bash
# Avec Docker Scout (intégré)
docker scout cves inventory-app

# Avec Trivy
trivy image inventory-app

# Avec Snyk
snyk container test inventory-app
```

---

## Volumes et Permissions

### Problème des Permissions

```dockerfile
# ❌ PROBLÈME : Volume créé par root
VOLUME /app/data
# Si le conteneur écrit en tant que root,
# l'hôte ne peut pas modifier ces fichiers!

# ✅ SOLUTION : Créer le volume avec le bon utilisateur
RUN mkdir -p /app/data && \
    chown -R appuser:appgroup /app/data

USER appuser

VOLUME /app/data
```

### Volumes en Lecture Seule

```yaml
# Pour les configurations qui ne doivent pas être modifiées
services:
  app:
    volumes:
      - ./config.yml:/app/config.yml:ro  # :ro = read-only
```

---

## Réseau et Isolation

### Principe : Moindre Privilège

```yaml
services:
  # ✅ Base de données : AUCUN port exposé
  database:
    expose:
      - "5432"  # Accessible uniquement en interne
    # PAS de ports: !

  # ✅ API interne : expose mais pas de mapping
  inventory-app:
    expose:
      - "8080"  # Accessible depuis le réseau Docker
    # PAS de ports: !

  # ✅ API Gateway : SEUL point d'accès externe
  api-gateway:
    ports:
      - "3000:3000"  # Accessible depuis l'hôte
```

### Réseaux Séparés

```yaml
networks:
  # Réseau public : accessible par API Gateway
  public-net:

  # Réseau privé : backends uniquement
  private-net:
    internal: true  # Pas d'accès Internet!

services:
  api-gateway:
    networks:
      - public-net
      - private-net  # Pont entre les deux

  database:
    networks:
      - private-net  # Isolée d'Internet!
```

---

## Health Checks

### Dockerfile HEALTHCHECK

```dockerfile
# Python/Flask
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Node.js/Express
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:3000/health || exit 1

# PostgreSQL
HEALTHCHECK --interval=10s --timeout=5s --retries=5 \
    CMD pg_isready -U ${DB_USER} || exit 1

# RabbitMQ
HEALTHCHECK --interval=30s --timeout=10s --retries=5 \
    CMD rabbitmq-diagnostics ping || exit 1
```

### docker-compose.yml HEALTHCHECK

```yaml
services:
  database:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s
```

### Vérifier les Health Checks

```bash
# Statut de santé
docker ps
# CONTAINER ID   IMAGE     STATUS
# abc123...      db        Up 2 mins (healthy)

# Inspecter le health check
docker inspect --format='{{json .State.Health}}' inventory-app | jq
```

---

## Restart Policies

### Configuration pour l'Audit

```yaml
services:
  inventory-app:
    restart: on-failure  # ← Requis par l'audit!
    # Autres options :
    # restart: "no"           # Jamais redémarrer
    # restart: always         # Toujours redémarrer
    # restart: unless-stopped # Sauf arrêt manuel
```

### Vérification

```bash
# Vérifier la politique de redémarrage
docker inspect -f "{{ .HostConfig.RestartPolicy }}" inventory-app
# Résultat attendu : {on-failure 0}
```

### Test de Résilience

```bash
# Tuer un conteneur pour simuler un crash
docker kill inventory-app

# Vérifier qu'il redémarre automatiquement
docker ps
# inventory-app devrait être "Up X seconds"

# Voir les logs de redémarrage
docker logs inventory-app
```

---

## Checklist Audit

### 📋 Avant de Soumettre

#### 1. Fichiers et Structure

- [ ] `README.md` complet avec instructions
- [ ] `.env` ajouté au `.gitignore`
- [ ] `.env.example` fourni avec des valeurs template
- [ ] Tous les Dockerfiles présents
- [ ] `docker-compose.yml` configuré

#### 2. Sécurité

- [ ] Aucun credential en dur dans le code
- [ ] Tous les services utilisent un utilisateur non-root
- [ ] Images avec versions spécifiques (pas `latest`)
- [ ] Volumes avec permissions correctes
- [ ] Seul api-gateway expose un port externe

```bash
# Vérifier qu'aucun credential n'est versionné
git log --all --full-history -- .env
# Doit être vide!

# Vérifier le .gitignore
cat .gitignore | grep .env
```

#### 3. Docker

- [ ] Toutes les images construites (pas pré-built sauf Alpine/Debian/Postgres/RabbitMQ)
- [ ] Multi-stage builds utilisés
- [ ] `.dockerignore` configuré
- [ ] Health checks définis
- [ ] Restart policy = `on-failure`

```bash
# Lister les images
docker images
# Vérifier que inventory-app, billing-app, api-gateway sont présents

# Vérifier les restart policies
docker inspect --format '{{.Name}} - {{.HostConfig.RestartPolicy.Name}}' $(docker ps -q)
```

#### 4. Volumes

- [ ] 3 volumes créés : `inventory-db-data`, `billing-db-data`, `api-gateway-logs`
- [ ] Volumes déclarés dans docker-compose.yml
- [ ] Données persistantes après `docker-compose down` (sans `-v`)

```bash
# Vérifier les volumes
docker volume ls
# Doit afficher les 3 volumes
```

#### 5. Réseau

- [ ] Un réseau Docker défini
- [ ] Tous les services connectés au même réseau
- [ ] Seul api-gateway accessible de l'extérieur (port 3000)

```bash
# Vérifier les réseaux
docker network ls

# Vérifier l'isolation
curl http://localhost:3000/api/movies  # ✅ Fonctionne
curl http://localhost:8080/api/movies  # ❌ Connection refused
```

#### 6. Fonctionnalités

- [ ] `docker-compose up` démarre tous les services
- [ ] GET `/api/movies` retourne les films
- [ ] POST `/api/movies` crée un film
- [ ] POST `/api/billing` crée une commande
- [ ] Arrêter `billing-app` n'empêche pas l'envoi de messages
- [ ] Redémarrer `billing-app` traite les messages en attente

```bash
# Test complet
docker-compose up -d

# Test Inventory
curl http://localhost:3000/api/movies

# Test Billing avec billing-app arrêté
docker stop billing-app
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":22,"number_of_items":10,"total_amount":50}'
# Doit retourner 200 OK

# Redémarrer billing-app
docker start billing-app
docker logs -f billing-app
# Doit afficher le traitement du message
```

---

## 🛡️ Commandes de Sécurité

### Scan de Vulnérabilités

```bash
# Docker Scout
docker scout quickview
docker scout cves inventory-app

# Trivy
trivy image inventory-app
trivy image api-gateway-app

# Snyk
snyk test --docker inventory-app
```

### Audit des Permissions

```bash
# Vérifier que les conteneurs n'exécutent pas en root
for container in $(docker ps --format '{{.Names}}'); do
  echo "=== $container ==="
  docker exec $container id
done

# Tous doivent afficher uid=1000 (pas uid=0 qui est root)
```

### Audit des Ports

```bash
# Lister tous les ports exposés
docker ps --format 'table {{.Names}}\t{{.Ports}}'

# Seul api-gateway doit avoir 0.0.0.0:3000->3000
```

---

## 🎯 Points Clés pour l'Audit

> **Le fichier .env est-il exclu de Git ?**

```bash
# Vérifier
cat .gitignore | grep .env

# Vérifier qu'il n'a jamais été commité
git log --all --full-history -- .env
```

---

> **Tous les fichiers du repo sont-ils propres de credentials ?**

```bash
# Rechercher des patterns suspects
grep -r "password\|secret\|api_key" --include="*.yml" --include="*.py" --include="*.js"
# Ne doit afficher que des variables d'environnement, pas de valeurs en dur!
```

---

> **Les services utilisent-ils des utilisateurs non-root ?**

```bash
# Vérifier chaque conteneur
docker exec inventory-app whoami
docker exec billing-app whoami
docker exec api-gateway-app whoami
# Tous doivent afficher : appuser (pas root!)
```

---

## 📚 Ressources

- [Docker Security Best Practices](https://docs.docker.com/develop/security-best-practices/)
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
- [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker)

---

*Prochain chapitre : [10-AUDIT-PREPARATION.md](./10-AUDIT-PREPARATION.md) - Préparation à l'Audit : Questions & Réponses*
