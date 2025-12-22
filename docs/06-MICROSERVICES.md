# 🏗️ Architecture Microservices

## Table des Matières
1. [Qu'est-ce qu'une architecture microservices ?](#quest-ce-quune-architecture-microservices-)
2. [Monolithe vs Microservices](#monolithe-vs-microservices)
3. [Avantages et Inconvénients](#avantages-et-inconvénients)
4. [Principes des Microservices](#principes-des-microservices)
5. [Patterns de Communication](#patterns-de-communication)
6. [API Gateway](#api-gateway)
7. [Architecture du Projet](#architecture-du-projet)

---

## Qu'est-ce qu'une architecture microservices ?

### Définition
Une **architecture microservices** est un style architectural où une application est composée de **petits services indépendants**, chacun exécutant un processus métier spécifique et communiquant via des APIs légères (HTTP, messages).

### Visualisation

```
┌────────────────────────────────────────────────────────────┐
│                   APPLICATION COMPLÈTE                      │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Service    │  │   Service    │  │   Service    │     │
│  │  Inventory   │  │   Billing    │  │   Gateway    │     │
│  │              │  │              │  │              │     │
│  │ • API REST   │  │ • Consumer   │  │ • Routage    │     │
│  │ • DB propre  │  │ • DB propre  │  │ • Auth       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
│  Chaque service :                                          │
│  ✓ Déployable indépendamment                              │
│  ✓ Base de données dédiée                                 │
│  ✓ Technologie propre (Python, Node, Go...)               │
│  ✓ Équipe dédiée possible                                 │
└────────────────────────────────────────────────────────────┘
```

---

## Monolithe vs Microservices

### Application Monolithique

```
┌────────────────────────────────────────┐
│        APPLICATION MONOLITHIQUE         │
│                                        │
│  ┌────────────────────────────────┐   │
│  │         Frontend               │   │
│  └────────────────────────────────┘   │
│  ┌────────────────────────────────┐   │
│  │      Business Logic            │   │
│  │  • Inventory                   │   │
│  │  • Billing                     │   │
│  │  • Users                       │   │
│  │  • Orders                      │   │
│  └────────────────────────────────┘   │
│  ┌────────────────────────────────┐   │
│  │      Data Access Layer         │   │
│  └────────────────────────────────┘   │
│               │                        │
│  ┌────────────▼───────────────────┐   │
│  │    Base de données unique      │   │
│  └────────────────────────────────┘   │
└────────────────────────────────────────┘

Tout est dans un seul bloc!
```

### Architecture Microservices

```
┌─────────────────────────────────────────────────────────────────┐
│                      MICROSERVICES                               │
│                                                                  │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐       │
│  │   Inventory   │  │    Billing    │  │     Users     │       │
│  │   Service     │  │    Service    │  │    Service    │       │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘       │
│          │                  │                  │               │
│  ┌───────▼───────┐  ┌───────▼───────┐  ┌───────▼───────┐       │
│  │  Inventory DB │  │  Billing DB   │  │   Users DB    │       │
│  └───────────────┘  └───────────────┘  └───────────────┘       │
│                                                                  │
│  Chaque service a sa propre base de données!                   │
└─────────────────────────────────────────────────────────────────┘
```

### Tableau Comparatif

| Aspect | Monolithe | Microservices |
|--------|-----------|---------------|
| **Architecture** | Un seul bloc | Services indépendants |
| **Base de données** | Une seule, partagée | Une par service |
| **Déploiement** | Tout ou rien | Service par service |
| **Scalabilité** | Verticale (+ de RAM/CPU) | Horizontale (+ d'instances) |
| **Technologie** | Une stack technique | Stack par service |
| **Complexité** | Simple au début | Complexe (réseau, orchestration) |
| **Maintenance** | Difficile à grande échelle | Facile (isolation) |
| **Performance** | Appels en mémoire (rapide) | Appels réseau (latence) |

---

## Avantages et Inconvénients

### ✅ Avantages des Microservices

| Avantage | Explication |
|----------|-------------|
| 🚀 **Scalabilité indépendante** | Scaler uniquement les services surchargés |
| 🔧 **Déploiement indépendant** | Déployer un service sans toucher aux autres |
| 🛠️ **Technologie flexible** | Chaque service peut utiliser sa propre stack |
| 👥 **Équipes autonomes** | Une équipe par service (responsabilité claire) |
| 🔒 **Isolation des pannes** | Une erreur dans un service n'affecte pas les autres |
| 📦 **Réutilisabilité** | Services réutilisables par différentes applications |

### ❌ Inconvénients des Microservices

| Inconvénient | Explication |
|--------------|-------------|
| 🌐 **Complexité réseau** | Communication via le réseau (latence, timeouts) |
| 🔧 **DevOps avancé** | Nécessite orchestration (Docker, Kubernetes) |
| 📊 **Monitoring complexe** | Tracer les requêtes à travers plusieurs services |
| 🗃️ **Données distribuées** | Pas de transactions ACID entre services |
| 🧪 **Tests complexes** | Tester l'ensemble des services ensemble |
| 🔄 **Déploiement orchestré** | Gérer les versions et dépendances entre services |

---

## Principes des Microservices

### 1. Un service = Une responsabilité

```
✅ BON : Services séparés par domaine métier
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│   Inventory    │  │    Billing     │  │     Users      │
│   (Produits)   │  │  (Paiements)   │  │ (Authentif.)   │
└────────────────┘  └────────────────┘  └────────────────┘

❌ MAUVAIS : Services par couche technique
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│    Frontend    │  │    Backend     │  │    Database    │
│    Service     │  │    Service     │  │    Service     │
└────────────────┘  └────────────────┘  └────────────────┘
(Ce n'est pas des microservices, c'est un monolithe distribué!)
```

### 2. Indépendance des données

```
✅ BON : Chaque service a sa propre DB
┌────────────────┐          ┌────────────────┐
│   Inventory    │          │    Billing     │
│    Service     │          │    Service     │
└────────┬───────┘          └────────┬───────┘
         │                           │
    ┌────▼────┐                 ┌────▼────┐
    │Inventory│                 │ Billing │
    │   DB    │                 │   DB    │
    └─────────┘                 └─────────┘

❌ MAUVAIS : DB partagée
┌────────────────┐          ┌────────────────┐
│   Inventory    │          │    Billing     │
│    Service     │          │    Service     │
└────────┬───────┘          └────────┬───────┘
         │                           │
         └──────────┬────────────────┘
                    │
               ┌────▼────┐
               │Shared DB│
               └─────────┘
```

### 3. Communication via API

```
┌────────────┐                    ┌────────────┐
│  Service A │──── HTTP REST ────►│  Service B │
└────────────┘                    └────────────┘

┌────────────┐                    ┌────────────┐
│  Service A │──── Messages ─────►│ RabbitMQ  │
└────────────┘                    └──────┬─────┘
                                         │
                                         ▼
                                  ┌────────────┐
                                  │  Service C │
                                  └────────────┘
```

### 4. Décentralisation

Chaque service doit pouvoir :
- Se déployer indépendamment
- Avoir son propre cycle de vie
- Choisir sa technologie
- Avoir son équipe dédiée (si nécessaire)

---

## Patterns de Communication

### 1. Communication Synchrone (REST)

```
┌──────────────┐    GET /api/movies    ┌──────────────┐
│              │─────────────────────► │              │
│  API Gateway │                        │  Inventory   │
│              │◄───────────────────── │   Service    │
└──────────────┘    200 OK + Data      └──────────────┘

• Simple et direct
• Bloquant (attente de réponse)
• Couplage fort
```

**Exemple :**
```javascript
// API Gateway appelle Inventory Service
const response = await fetch('http://inventory-app:8080/api/movies');
const movies = await response.json();
return movies;
```

### 2. Communication Asynchrone (Messages)

```
┌──────────────┐    POST /api/billing   ┌──────────────┐
│              │──────────────────────► │              │
│  API Gateway │                         │  RabbitMQ    │
│              │◄────────────────────── │    Queue     │
└──────────────┘    202 Accepted        └──────┬───────┘
                                               │
                                               │ Consomme
                                               ▼
                                        ┌──────────────┐
                                        │   Billing    │
                                        │   Service    │
                                        └──────────────┘

• Non-bloquant (réponse immédiate)
• Résilience (retry automatique)
• Couplage faible
```

**Exemple :**
```javascript
// API Gateway publie un message
await rabbitMQ.sendToQueue('billing_queue', {
  user_id: 20,
  total_amount: 250
});
// Retourne immédiatement 200 OK

// Billing Service consomme plus tard
channel.consume('billing_queue', (msg) => {
  const order = JSON.parse(msg.content);
  saveToDatabase(order);
});
```

---

## API Gateway

### Qu'est-ce qu'une API Gateway ?

Une **API Gateway** est un **point d'entrée unique** pour tous les clients. Elle route les requêtes vers les microservices appropriés.

```
                                  Port 3000
                                     │
                              ┌──────▼─────┐
                              │    API     │
                              │  Gateway   │
                              └──────┬─────┘
                                     │
              ┌──────────────────────┼──────────────────────┐
              │                      │                      │
      GET /api/movies         POST /api/billing     GET /health
              │                      │                      │
      ┌───────▼───────┐      ┌──────▼──────┐      ┌───────▼────┐
      │  Inventory    │      │  RabbitMQ   │      │  Gateway   │
      │   Service     │      │   Queue     │      │ (internal) │
      └───────────────┘      └──────┬──────┘      └────────────┘
                                    │
                             ┌──────▼──────┐
                             │   Billing   │
                             │   Service   │
                             └─────────────┘
```

### Responsabilités de l'API Gateway

| Responsabilité | Description |
|----------------|-------------|
| 🚦 **Routage** | Diriger les requêtes vers le bon service |
| 🔐 **Authentification** | Vérifier l'identité des clients |
| 🛡️ **Autorisation** | Vérifier les permissions |
| 📊 **Logging** | Enregistrer toutes les requêtes |
| 🔄 **Load Balancing** | Répartir la charge entre instances |
| 🚫 **Rate Limiting** | Limiter le nombre de requêtes |
| 📝 **Transformation** | Adapter les formats de données |
| 📈 **Monitoring** | Métriques et health checks |

---

## Architecture du Projet

### Schéma Complet

```
                         Client (Postman, Browser)
                                    │
                                    │ Port 3000
                                    ▼
                         ┌──────────────────┐
                         │   API Gateway    │ ← Seul point d'entrée
                         │  (Express.js)    │
                         └────────┬─────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        │ GET/POST/PUT/DELETE     │ POST /api/billing       │
        │ /api/movies             │                         │
        │                         │                         │
┌───────▼────────┐        ┌───────▼────────┐        ┌──────────┐
│  Inventory     │        │    RabbitMQ    │        │ Billing  │
│   Service      │        │     Queue      │        │ Service  │
│   (Flask)      │        │                │        │(Consumer)│
└───────┬────────┘        └────────────────┘        └────┬─────┘
        │                         │                      │
        │                         └──────► Consomme ◄────┘
        │                                                 │
┌───────▼────────┐                               ┌───────▼──────┐
│  Inventory DB  │                               │  Billing DB  │
│  (PostgreSQL)  │                               │ (PostgreSQL) │
└────────────────┘                               └──────────────┘

Flux synchrone : API Gateway ──REST──► Inventory Service
Flux asynchrone : API Gateway ──MQ───► RabbitMQ ──► Billing Service
```

### Services du Projet

| Service | Rôle | Technologie | Port | DB |
|---------|------|-------------|------|-----|
| **api-gateway** | Point d'entrée unique, routage | Node.js/Express | 3000 | Non |
| **inventory-app** | CRUD films | Python/Flask | 8080 | PostgreSQL |
| **billing-app** | Consumer commandes | Python | - | PostgreSQL |
| **rabbitmq** | File de messages | RabbitMQ | 5672 | Non |
| **inventory-db** | Base de données inventory | PostgreSQL | 5432 | - |
| **billing-db** | Base de données billing | PostgreSQL | 5432 | - |

### Flux de Données

#### Flux 1 : Récupérer les films

```
1. Client ──GET /api/movies──► API Gateway
2. API Gateway ──GET /api/movies──► Inventory Service
3. Inventory Service ──SQL──► Inventory DB
4. Inventory DB ──Data──► Inventory Service
5. Inventory Service ──JSON──► API Gateway
6. API Gateway ──JSON──► Client
```

#### Flux 2 : Créer une commande

```
1. Client ──POST /api/billing──► API Gateway
2. API Gateway ──Publish Message──► RabbitMQ Queue
3. API Gateway ──200 OK──► Client (réponse immédiate!)
4. (plus tard) Billing Service ──Consume──► RabbitMQ Queue
5. Billing Service ──INSERT──► Billing DB
```

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce qu'une architecture microservices ?**

**Réponse :**
Une architecture microservices est un style architectural où une application est composée de petits services indépendants, chacun exécutant un processus métier spécifique. Chaque service :
- Est déployable indépendamment
- A sa propre base de données
- Communique via des APIs (HTTP ou messages)
- Peut utiliser sa propre technologie

---

> **Question : Pourquoi utilise-t-on une architecture microservices ?**

**Réponse :**
Les microservices permettent :
- **Scalabilité** : Scaler uniquement les services nécessaires
- **Déploiement indépendant** : Déployer un service sans impacter les autres
- **Flexibilité technologique** : Choisir la meilleure technologie par service
- **Isolation des pannes** : Une erreur dans un service n'affecte pas les autres
- **Équipes autonomes** : Chaque équipe peut travailler indépendamment

---

> **Question : L'architecture reflète-t-elle celle imposée par le sujet ?**

**Vérification :**
- ✅ 6 services (2 DBs, 2 apps, 1 gateway, 1 RabbitMQ)
- ✅ Communication synchrone (Gateway ←→ Inventory)
- ✅ Communication asynchrone (Gateway → RabbitMQ → Billing)
- ✅ Isolation des données (2 bases PostgreSQL séparées)
- ✅ Un seul point d'entrée externe (Gateway:3000)

---

## 📚 Ressources

- [Microservices.io](https://microservices.io/)
- [Martin Fowler - Microservices](https://martinfowler.com/articles/microservices.html)

---

*Prochain chapitre : [07-RABBITMQ-QUEUES.md](./07-RABBITMQ-QUEUES.md) - RabbitMQ et Files de Messages*
