# 🌐 Réseaux Docker : Communication Inter-Conteneurs

## Table des Matières
1. [Qu'est-ce qu'un réseau Docker ?](#quest-ce-quun-réseau-docker-)
2. [Types de réseaux](#types-de-réseaux)
3. [Réseau Bridge](#réseau-bridge)
4. [Communication entre conteneurs](#communication-entre-conteneurs)
5. [Isolation réseau](#isolation-réseau)
6. [DNS et découverte de services](#dns-et-découverte-de-services)
7. [Commandes réseau](#commandes-réseau)
8. [Cas pratique : play-with-containers](#cas-pratique--play-with-containers)

---

## Qu'est-ce qu'un réseau Docker ?

### Définition
Un **réseau Docker** permet aux conteneurs de communiquer entre eux et avec le monde extérieur. Il fournit l'isolation et la connectivité nécessaires pour les architectures distribuées.

### Pourquoi utiliser les réseaux Docker ?

```
Sans réseau Docker personnalisé :
┌─────────────┐     ┌─────────────┐
│ Conteneur A │     │ Conteneur B │
└──────┬──────┘     └──────┬──────┘
       │                   │
       └───────┬───────────┘
           Difficile de communiquer !
           (nécessite exposition de ports)

Avec réseau Docker :
┌─────────────────────────────────────┐
│          app-network                │
│  ┌──────────┐      ┌──────────┐    │
│  │Container│◄─────►│Container │    │
│  │    A    │      │    B     │    │
│  └──────────┘      └──────────┘    │
└─────────────────────────────────────┘
   Communication par nom de service !
```

**Avantages :**
- 🔒 **Isolation** : Séparer les environnements (dev, test, prod)
- 🏷️ **Découverte automatique** : Résolution DNS par nom de conteneur
- 🔐 **Sécurité** : Contrôler qui communique avec qui
- 📦 **Portabilité** : Configuration déclarative

---

## Types de réseaux

Docker propose plusieurs drivers de réseau :

| Type | Description | Cas d'usage |
|------|-------------|-------------|
| **bridge** | Réseau privé sur l'hôte | Applications multi-conteneurs sur un seul hôte |
| **host** | Utilise le réseau de l'hôte | Performance maximale, pas d'isolation |
| **overlay** | Réseau multi-hôtes | Docker Swarm, Kubernetes |
| **macvlan** | Attribue une adresse MAC | Conteneurs doivent apparaître comme des machines physiques |
| **none** | Aucun réseau | Isolation complète |

**Pour ce projet, nous utilisons `bridge`** 🌉

---

## Réseau Bridge

### Concept

Le driver **bridge** crée un réseau virtuel isolé sur l'hôte Docker.

```
┌─────────────────────────────────────────────────────────────┐
│                       Docker Host                            │
│                                                              │
│  ┌────────────────────────────────────────────────────┐     │
│  │          app-network (bridge)                      │     │
│  │          Sous-réseau : 172.18.0.0/16              │     │
│  │                                                    │     │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────┐  │     │
│  │  │ inventory   │  │  billing    │  │ rabbitmq │  │     │
│  │  │    -app     │  │    -app     │  │          │  │     │
│  │  │ 172.18.0.2  │  │ 172.18.0.3  │  │172.18.0.4│  │     │
│  │  └──────┬──────┘  └──────┬──────┘  └────┬─────┘  │     │
│  │         │                │               │        │     │
│  │         └────────────────┴───────────────┘        │     │
│  │              Communication interne                │     │
│  └────────────────────────────────────────────────────┘     │
│                          │                                  │
│                    ┌─────▼─────┐                           │
│                    │  Docker0  │ Bridge virtuel            │
│                    └─────┬─────┘                           │
└──────────────────────────┼──────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │  Internet   │
                    └─────────────┘
```

### Réseau Bridge par Défaut vs Personnalisé

```bash
# Réseau bridge par défaut : docker0
docker network ls
# NETWORK ID     NAME      DRIVER    SCOPE
# xxxxxxxxxxxx   bridge    bridge    local
```

| Fonctionnalité | Bridge par défaut | Bridge personnalisé |
|----------------|-------------------|---------------------|
| **Résolution DNS** | ❌ Non (IPs uniquement) | ✅ Oui (noms de conteneurs) |
| **Isolation** | Tous les conteneurs ensemble | Isolé par réseau |
| **Configuration** | Limitée | Avancée |
| **Recommandation** | ⚠️ Pour tests rapides | ✅ **Pour production** |

---

## Communication entre conteneurs

### Méthode 1 : Par Nom de Service (Recommandé)

```yaml
# docker-compose.yml
services:
  database:
    image: postgres:15-alpine
    networks:
      - app-network
  
  app:
    image: python:3.11-alpine
    environment:
      DB_HOST: database   # ← Utilise le nom du service!
      DB_PORT: 5432
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

```python
# Dans l'application Python
import os
import psycopg2

conn = psycopg2.connect(
    host="database",     # ← Résolution DNS automatique!
    port=5432,
    database="mydb",
    user="user",
    password="pass"
)
```

### Méthode 2 : Par Nom de Conteneur

```yaml
services:
  database:
    container_name: my-postgres  # Nom explicite
    networks:
      - app-network
  
  app:
    environment:
      DB_HOST: my-postgres   # ← Utilise le nom du conteneur
```

### Méthode 3 : Par Alias

```yaml
services:
  database:
    networks:
      app-network:
        aliases:
          - db
          - postgres
  
  app:
    environment:
      DB_HOST: db   # ← Alias
```

---

## Isolation réseau

### Séparation des réseaux

```yaml
version: '3.8'

services:
  # Frontend accessible publiquement
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    networks:
      - frontend-net

  # API accessible par frontend ET backend
  api:
    image: mon-api
    networks:
      - frontend-net
      - backend-net

  # Base de données accessible UNIQUEMENT par l'API
  database:
    image: postgres:15-alpine
    networks:
      - backend-net     # ← Pas de frontend-net!

networks:
  frontend-net:
  backend-net:
```

**Architecture :**
```
┌─────────────────────────────────────────────────┐
│             frontend-net                        │
│  ┌───────┐             ┌─────┐                 │
│  │ nginx │◄───────────►│ api │                 │
│  └───────┘             └──┬──┘                 │
└────────────────────────────┼────────────────────┘
                             │
┌────────────────────────────┼────────────────────┐
│             backend-net    │                    │
│                        ┌───▼───┐                │
│                        │  api  │                │
│                        └───┬───┘                │
│                            │                    │
│                        ┌───▼────┐               │
│                        │database│               │
│                        └────────┘               │
└─────────────────────────────────────────────────┘

nginx ne peut PAS accéder directement à database! ✅
```

### Conteneurs isolés

```yaml
services:
  isolated-app:
    image: alpine
    networks:
      - isolated-net
    # Ce conteneur ne peut communiquer qu'avec d'autres
    # conteneurs du réseau isolated-net

networks:
  isolated-net:
    driver: bridge
    internal: true   # ← Pas d'accès Internet!
```

---

## DNS et découverte de services

### Serveur DNS intégré

Docker Compose configure automatiquement un **serveur DNS** pour chaque réseau personnalisé.

```yaml
services:
  app:
    networks:
      - app-network
  database:
    networks:
      - app-network

networks:
  app-network:
```

**Résolution DNS :**
```bash
# Dans le conteneur app :
$ ping database
PING database (172.18.0.3): 56 data bytes
64 bytes from 172.18.0.3: seq=0 ttl=64 time=0.123 ms

$ nslookup database
Server:    127.0.0.11
Address:   127.0.0.11:53

Name:      database
Address:   172.18.0.3
```

### Serveur DNS interne : 127.0.0.11

Tous les conteneurs utilisent `127.0.0.11:53` comme serveur DNS.

```bash
$ docker exec app cat /etc/resolv.conf
nameserver 127.0.0.11
options ndots:0
```

---

## Commandes réseau

### Gestion des réseaux

```bash
# Lister les réseaux
docker network ls

# Créer un réseau
docker network create mon-reseau
docker network create --driver bridge --subnet 172.20.0.0/16 mon-reseau

# Inspecter un réseau
docker network inspect mon-reseau

# Connecter un conteneur à un réseau
docker network connect mon-reseau mon-conteneur

# Déconnecter un conteneur d'un réseau
docker network disconnect mon-reseau mon-conteneur

# Supprimer un réseau
docker network rm mon-reseau

# Supprimer les réseaux non utilisés
docker network prune
```

### Inspecter la connectivité

```bash
# Voir les conteneurs connectés à un réseau
docker network inspect app-network

# Obtenir l'IP d'un conteneur
docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' mon-conteneur

# Tester la connectivité depuis un conteneur
docker exec mon-conteneur ping autre-conteneur
docker exec mon-conteneur curl http://autre-conteneur:8080
```

---

## Cas pratique : play-with-containers

### Architecture réseau du projet

```yaml
version: '3.8'

services:
  inventory-db:
    networks:
      - backend-network

  inventory-app:
    networks:
      - backend-network

  billing-db:
    networks:
      - backend-network

  billing-app:
    networks:
      - backend-network

  rabbitmq:
    networks:
      - backend-network

  api-gateway:
    ports:
      - "3000:3000"    # ← Seul point d'entrée externe!
    networks:
      - backend-network

networks:
  backend-network:
    driver: bridge
```

### Schéma de communication

```
                        Port 3000 (EXPOSÉ)
                               ▲
                               │
┌──────────────────────────────┼───────────────────────────────┐
│                    backend-network                            │
│                              │                                │
│                       ┌──────┴──────┐                         │
│                       │ api-gateway │                         │
│                       └──────┬──────┘                         │
│                              │                                │
│              ┌───────────────┼───────────────┐                │
│              │               │               │                │
│      ┌───────▼────┐   ┌──────▼─────┐   ┌────▼────┐           │
│      │inventory   │   │  billing   │   │rabbitmq │           │
│      │   -app     │   │   -app     │   │         │           │
│      └──────┬─────┘   └──────┬─────┘   └─────────┘           │
│             │                │                                │
│      ┌──────▼──────┐  ┌──────▼──────┐                        │
│      │ inventory   │  │   billing   │                        │
│      │    -db      │  │    -db      │                        │
│      └─────────────┘  └─────────────┘                        │
│                                                               │
│  Tous les services peuvent communiquer entre eux             │
│  MAIS seul api-gateway est accessible de l'extérieur         │
└───────────────────────────────────────────────────────────────┘
```

### Variables de connexion

```python
# inventory-app se connecte à inventory-db
DB_HOST = "inventory-db"    # Nom du service!
DB_PORT = 5432

# billing-app se connecte à RabbitMQ
RABBITMQ_HOST = "rabbitmq"  # Nom du service!

# api-gateway se connecte à inventory-app
INVENTORY_URL = "http://inventory-app:8080"
```

### Vérification de l'isolation

```bash
# Lancer l'infrastructure
docker-compose up -d

# Tester depuis l'extérieur : ✅ Fonctionne
curl http://localhost:3000/api/movies

# Tester l'accès direct à inventory-app : ❌ Impossible
curl http://localhost:8080/api/movies
# curl: (7) Failed to connect to localhost port 8080: Connection refused

# Seul api-gateway est exposé! ✅
```

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce que le réseau Docker ?**

**Réponse :**
Le réseau Docker permet aux conteneurs de communiquer entre eux et avec l'extérieur. Il fournit l'isolation réseau et la découverte automatique de services par DNS.

---

> **Question : Pourquoi utilise-t-on le réseau Docker ?**

**Réponse :**
- **Isolation** : Séparer les conteneurs par environnement ou fonction
- **Découverte automatique** : Les conteneurs se trouvent par leur nom
- **Sécurité** : Contrôler les communications entre services
- **Simplicité** : Configuration déclarative dans docker-compose

---

> **Question : La connexion à api-gateway est-elle la seule exposée depuis l'extérieur ?**

**Réponse :**
Oui, seul api-gateway a un port mappé (`3000:3000`). Tous les autres services (inventory-app, billing-app, databases) utilisent `expose` sans mapping de port, donc ils ne sont accessibles que depuis l'intérieur du réseau Docker.

---

## 🧪 Tests de Connectivité

```bash
# Entrer dans le conteneur api-gateway
docker exec -it api-gateway-app sh

# Tester la résolution DNS
nslookup inventory-app
# Doit retourner une IP

# Tester la connectivité HTTP
curl http://inventory-app:8080/api/movies
# Doit retourner la liste des films

# Ping RabbitMQ
ping -c 3 rabbitmq
# Doit réussir
```

---

## 📚 Ressources

- [Docker Network Documentation](https://docs.docker.com/network/)
- [Networking in Compose](https://docs.docker.com/compose/networking/)

---

*Prochain chapitre : [05-DOCKER-VOLUMES.md](./05-DOCKER-VOLUMES.md) - Volumes Docker : Persistance des Données*
