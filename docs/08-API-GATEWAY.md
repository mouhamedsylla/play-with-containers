# 🚪 API Gateway : Conception et Implémentation

## Table des Matières
1. [Qu'est-ce qu'une API Gateway ?](#quest-ce-quune-api-gateway-)
2. [Responsabilités](#responsabilités)
3. [Architecture](#architecture)
4. [Implémentation Node.js](#implémentation-nodejs)
5. [Routes et Endpoints](#routes-et-endpoints)
6. [Gestion des Erreurs](#gestion-des-erreurs)
7. [Logging](#logging)
8. [Dockerfile API Gateway](#dockerfile-api-gateway)

---

## Qu'est-ce qu'une API Gateway ?

### Définition
Une **API Gateway** est un **serveur qui agit comme point d'entrée unique** pour un ensemble de microservices. Elle route les requêtes vers les services backend appropriés et peut effectuer des transformations, de l'authentification, du logging, etc.

### Schéma

```
                         Clients
                    (Web, Mobile, Desktop)
                            │
                            │ Une seule entrée
                            ▼
                ┌───────────────────────┐
                │     API Gateway       │
                │   (Port 3000)         │
                │                       │
                │  • Routage            │
                │  • Authentification   │
                │  • Logging            │
                │  • Rate limiting      │
                └───────────┬───────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│   Inventory   │   │    Billing    │   │     Users     │
│   Service     │   │    Service    │   │    Service    │
└───────────────┘   └───────────────┘   └───────────────┘

Sans API Gateway, les clients devraient connaître tous les services!
```

---

## Responsabilités

### 1. Routage (Routing)

Diriger chaque requête vers le bon service backend.

```javascript
// GET /api/movies → Inventory Service
// POST /api/billing → RabbitMQ Queue
// GET /api/users → Users Service

app.get('/api/movies', async (req, res) => {
  const response = await fetch('http://inventory-app:8080/api/movies');
  const data = await response.json();
  res.json(data);
});
```

### 2. Agrégation de Données

Combiner les réponses de plusieurs services.

```javascript
// GET /api/dashboard → Appelle Inventory + Billing + Users
app.get('/api/dashboard', async (req, res) => {
  const [movies, orders, users] = await Promise.all([
    fetch('http://inventory-app:8080/api/movies'),
    fetch('http://billing-app:8080/api/orders'),
    fetch('http://users-app:8080/api/users')
  ]);
  
  res.json({
    movies: await movies.json(),
    orders: await orders.json(),
    users: await users.json()
  });
});
```

### 3. Authentification & Autorisation

Vérifier l'identité et les permissions avant de router.

```javascript
app.use('/api/admin/*', authMiddleware);

function authMiddleware(req, res, next) {
  const token = req.headers.authorization;
  
  if (!token || !isValidToken(token)) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  
  next();
}
```

### 4. Rate Limiting

Limiter le nombre de requêtes par client.

```javascript
const rateLimit = require('express-rate-limit');

const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100 // Max 100 requêtes
});

app.use('/api/', limiter);
```

### 5. Logging & Monitoring

Enregistrer toutes les requêtes pour analyse.

```javascript
app.use((req, res, next) => {
  const start = Date.now();
  
  res.on('finish', () => {
    const duration = Date.now() - start;
    console.log(`${req.method} ${req.path} - ${res.statusCode} - ${duration}ms`);
    
    // Sauvegarder dans un fichier de log
    fs.appendFileSync('/app/logs/access.log', 
      `${new Date().toISOString()} ${req.method} ${req.path} ${res.statusCode} ${duration}ms\n`
    );
  });
  
  next();
});
```

### 6. Transformation de Données

Adapter les formats entre clients et services.

```javascript
// Client envoie : { movieTitle: "Avatar" }
// Service attend : { title: "Avatar" }

app.post('/api/movies', async (req, res) => {
  const transformedData = {
    title: req.body.movieTitle,
    description: req.body.movieDesc
  };
  
  const response = await fetch('http://inventory-app:8080/api/movies', {
    method: 'POST',
    body: JSON.stringify(transformedData)
  });
  
  res.json(await response.json());
});
```

---

## Architecture

### Structure du Projet API Gateway

```
api-gateway/
├── Dockerfile
├── package.json
├── .dockerignore
├── src/
│   ├── index.js              # Point d'entrée
│   ├── routes/
│   │   ├── inventory.js      # Routes pour inventory
│   │   ├── billing.js        # Routes pour billing
│   │   └── health.js         # Health check
│   ├── services/
│   │   ├── inventoryService.js
│   │   └── rabbitMQService.js
│   ├── middleware/
│   │   ├── logger.js
│   │   └── errorHandler.js
│   └── config/
│       └── config.js
└── logs/
    └── .gitkeep
```

---

## Implémentation Node.js

### package.json

```json
{
  "name": "api-gateway",
  "version": "1.0.0",
  "description": "API Gateway for play-with-containers",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "dev": "nodemon src/index.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "amqplib": "^0.10.3",
    "morgan": "^1.10.0",
    "cors": "^2.8.5",
    "dotenv": "^16.0.3"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
```

### src/index.js

```javascript
const express = require('express');
const cors = require('cors');
const morgan = require('morgan');
const fs = require('fs');
const path = require('path');
require('dotenv').config();

const inventoryRoutes = require('./routes/inventory');
const billingRoutes = require('./routes/billing');
const healthRoutes = require('./routes/health');
const errorHandler = require('./middleware/errorHandler');

const app = express();
const PORT = process.env.PORT || 3000;

// Créer le dossier logs s'il n'existe pas
const logsDir = path.join(__dirname, '../logs');
if (!fs.existsSync(logsDir)) {
  fs.mkdirSync(logsDir, { recursive: true });
}

// Middleware
app.use(cors());
app.use(express.json());

// Logger : console + fichier
const accessLogStream = fs.createWriteStream(
  path.join(logsDir, 'access.log'),
  { flags: 'a' }
);
app.use(morgan('combined', { stream: accessLogStream }));
app.use(morgan('dev')); // Console

// Routes
app.use('/api/movies', inventoryRoutes);
app.use('/api/billing', billingRoutes);
app.use('/health', healthRoutes);

// Route par défaut
app.get('/', (req, res) => {
  res.json({
    message: 'API Gateway - play-with-containers',
    endpoints: {
      inventory: '/api/movies',
      billing: '/api/billing',
      health: '/health'
    }
  });
});

// Gestion des erreurs
app.use(errorHandler);

// Démarrage du serveur
app.listen(PORT, '0.0.0.0', () => {
  console.log(`🚀 API Gateway running on port ${PORT}`);
});
```

### src/routes/inventory.js

```javascript
const express = require('express');
const router = express.Router();

const INVENTORY_SERVICE_URL = process.env.INVENTORY_SERVICE_URL || 'http://inventory-app:8080';

// GET /api/movies
router.get('/', async (req, res, next) => {
  try {
    const response = await fetch(`${INVENTORY_SERVICE_URL}/api/movies`);
    
    if (!response.ok) {
      return res.status(response.status).json({
        error: 'Inventory service error'
      });
    }
    
    const data = await response.json();
    res.json(data);
  } catch (error) {
    next(error);
  }
});

// GET /api/movies/:id
router.get('/:id', async (req, res, next) => {
  try {
    const { id } = req.params;
    const response = await fetch(`${INVENTORY_SERVICE_URL}/api/movies/${id}`);
    
    if (!response.ok) {
      return res.status(response.status).json({
        error: 'Movie not found'
      });
    }
    
    const data = await response.json();
    res.json(data);
  } catch (error) {
    next(error);
  }
});

// POST /api/movies
router.post('/', async (req, res, next) => {
  try {
    const response = await fetch(`${INVENTORY_SERVICE_URL}/api/movies`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(req.body)
    });
    
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    next(error);
  }
});

// PUT /api/movies/:id
router.put('/:id', async (req, res, next) => {
  try {
    const { id } = req.params;
    const response = await fetch(`${INVENTORY_SERVICE_URL}/api/movies/${id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(req.body)
    });
    
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    next(error);
  }
});

// DELETE /api/movies/:id
router.delete('/:id', async (req, res, next) => {
  try {
    const { id } = req.params;
    const response = await fetch(`${INVENTORY_SERVICE_URL}/api/movies/${id}`, {
      method: 'DELETE'
    });
    
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    next(error);
  }
});

module.exports = router;
```

### src/routes/billing.js

```javascript
const express = require('express');
const router = express.Router();
const RabbitMQService = require('../services/rabbitMQService');

let rabbitMQ;

// Initialiser RabbitMQ
(async () => {
  rabbitMQ = new RabbitMQService();
  await rabbitMQ.connect();
})();

// POST /api/billing
router.post('/', async (req, res, next) => {
  try {
    const { user_id, number_of_items, total_amount } = req.body;
    
    // Validation
    if (!user_id || !number_of_items || !total_amount) {
      return res.status(400).json({
        error: 'Missing required fields: user_id, number_of_items, total_amount'
      });
    }
    
    // Envoyer à RabbitMQ
    await rabbitMQ.sendBillingOrder({
      user_id,
      number_of_items,
      total_amount
    });
    
    res.status(200).json({
      message: 'Billing order received and queued'
    });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
```

### src/routes/health.js

```javascript
const express = require('express');
const router = express.Router();

// GET /health
router.get('/', (req, res) => {
  res.status(200).json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    uptime: process.uptime()
  });
});

module.exports = router;
```

### src/services/rabbitMQService.js

```javascript
const amqp = require('amqplib');

class RabbitMQService {
  constructor() {
    this.connection = null;
    this.channel = null;
    this.QUEUE_NAME = 'billing_queue';
  }

  async connect() {
    try {
      const RABBITMQ_HOST = process.env.RABBITMQ_HOST || 'localhost';
      const RABBITMQ_USER = process.env.RABBITMQ_USER || 'guest';
      const RABBITMQ_PASS = process.env.RABBITMQ_PASSWORD || 'guest';

      const url = `amqp://${RABBITMQ_USER}:${RABBITMQ_PASS}@${RABBITMQ_HOST}:5672`;
      
      this.connection = await amqp.connect(url);
      this.channel = await this.connection.createChannel();
      
      await this.channel.assertQueue(this.QUEUE_NAME, {
        durable: true
      });

      console.log('✅ Connected to RabbitMQ');
    } catch (error) {
      console.error('❌ RabbitMQ connection error:', error);
      throw error;
    }
  }

  async sendBillingOrder(orderData) {
    try {
      const message = JSON.stringify(orderData);
      
      this.channel.sendToQueue(
        this.QUEUE_NAME,
        Buffer.from(message),
        { persistent: true }
      );

      console.log('📤 Message sent to RabbitMQ:', orderData);
    } catch (error) {
      console.error('❌ Error sending message:', error);
      throw error;
    }
  }

  async close() {
    if (this.channel) await this.channel.close();
    if (this.connection) await this.connection.close();
  }
}

module.exports = RabbitMQService;
```

### src/middleware/errorHandler.js

```javascript
function errorHandler(err, req, res, next) {
  console.error('Error:', err);

  const statusCode = err.statusCode || 500;
  const message = err.message || 'Internal Server Error';

  res.status(statusCode).json({
    error: message,
    timestamp: new Date().toISOString(),
    path: req.path
  });
}

module.exports = errorHandler;
```

---

## Routes et Endpoints

### Endpoints Inventory (Proxy vers inventory-app)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/movies` | Récupérer tous les films |
| GET | `/api/movies/:id` | Récupérer un film |
| POST | `/api/movies` | Créer un film |
| PUT | `/api/movies/:id` | Modifier un film |
| DELETE | `/api/movies/:id` | Supprimer un film |

### Endpoints Billing (RabbitMQ)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/billing` | Créer une commande (via queue) |

### Autres Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Information de l'API |
| GET | `/health` | Health check |

---

## Gestion des Erreurs

### try/catch dans les routes

```javascript
router.get('/', async (req, res, next) => {
  try {
    // Code qui peut throw
    const response = await fetch(url);
    res.json(data);
  } catch (error) {
    next(error);  // Passe au middleware d'erreur
  }
});
```

### Middleware d'erreur global

```javascript
app.use((err, req, res, next) => {
  console.error(err);
  
  res.status(err.statusCode || 500).json({
    error: err.message || 'Internal Server Error'
  });
});
```

---

## Logging

### Structure des logs

```
logs/
├── access.log     # Toutes les requêtes HTTP
└── error.log      # Erreurs (optionnel)
```

### Format des logs

```
2025-12-16T10:30:45.123Z GET /api/movies 200 45ms
2025-12-16T10:31:12.456Z POST /api/billing 200 12ms
2025-12-16T10:32:03.789Z GET /api/movies/999 404 8ms
```

### Configuration morgan

```javascript
const morgan = require('morgan');

// Format personnalisé
morgan.token('timestamp', () => new Date().toISOString());

app.use(morgan(':timestamp :method :url :status :response-time ms'));
```

---

## Dockerfile API Gateway

```dockerfile
# ============================================
# Stage 1: Builder
# ============================================
FROM node:20-alpine3.18 AS builder

WORKDIR /app

# Copier les fichiers de dépendances
COPY package*.json ./

# Installer les dépendances
RUN npm ci --only=production

# ============================================
# Stage 2: Runtime
# ============================================
FROM node:20-alpine3.18

LABEL maintainer="votre-email@example.com"
LABEL description="API Gateway for play-with-containers"

WORKDIR /app

# Installer curl pour healthcheck
RUN apk add --no-cache curl

# Créer utilisateur non-root
RUN addgroup -g 1000 appgroup && \
    adduser -u 1000 -G appgroup -D appuser

# Copier node_modules depuis builder
COPY --from=builder /app/node_modules ./node_modules

# Copier le code source
COPY --chown=appuser:appgroup . .

# Créer le dossier logs
RUN mkdir -p logs && chown -R appuser:appgroup logs

# Changer vers utilisateur non-root
USER appuser

# Variables d'environnement
ENV NODE_ENV=production \
    PORT=3000

# Port exposé
EXPOSE 3000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:3000/health || exit 1

# Commande de démarrage
CMD ["node", "src/index.js"]
```

### .dockerignore

```dockerignore
node_modules
npm-debug.log
.env
.git
.gitignore
README.md
logs/*.log
```

---

## 🎯 Points Clés pour l'Audit

> **L'API Gateway est-elle accessible sur le port 3000 ?**

```bash
curl http://localhost:3000/api/movies
# Doit retourner la liste des films ✅
```

---

> **Les logs sont-ils sauvegardés dans un volume ?**

```yaml
# docker-compose.yml
services:
  api-gateway:
    volumes:
      - api-gateway-logs:/app/logs

volumes:
  api-gateway-logs:
```

```bash
# Vérifier les logs
docker exec api-gateway-app cat /app/logs/access.log
```

---

> **Les requêtes passent-elles bien par l'API Gateway ?**

Test :
1. Appeler l'API Gateway : `curl http://localhost:3000/api/movies` ✅
2. Essayer d'accéder directement à inventory-app : `curl http://localhost:8080/api/movies` ❌ (Pas de port exposé)

---

## 📚 Ressources

- [Express.js Documentation](https://expressjs.com/)
- [API Gateway Pattern](https://microservices.io/patterns/apigateway.html)

---

*Prochain chapitre : [09-SECURITE-BEST-PRACTICES.md](./09-SECURITE-BEST-PRACTICES.md) - Sécurité et Bonnes Pratiques*
