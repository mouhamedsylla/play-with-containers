# 🐰 RabbitMQ et Files de Messages

## Table des Matières
1. [Qu'est-ce qu'une file de messages (Queue) ?](#quest-ce-quune-file-de-messages-queue-)
2. [Qu'est-ce que RabbitMQ ?](#quest-ce-que-rabbitmq-)
3. [Concepts Clés](#concepts-clés)
4. [Patterns de Messaging](#patterns-de-messaging)
5. [Avantages du Messaging](#avantages-du-messaging)
6. [RabbitMQ dans le Projet](#rabbitmq-dans-le-projet)
7. [Implémentation Pratique](#implémentation-pratique)

---

## Qu'est-ce qu'une file de messages (Queue) ?

### Définition
Une **file de messages** (ou **queue**) est une structure de données qui stocke temporairement des messages entre un **producteur** (qui envoie) et un **consommateur** (qui reçoit), selon le principe **FIFO** (First In, First Out).

### Analogie : File d'Attente à la Poste

```
         PRODUCTEUR                QUEUE                 CONSOMMATEUR
           (vous)              (file d'attente)          (guichetier)
              │                                               │
              │  1. Dépose lettre                            │
              ├───────────────►┌───┐                         │
              │                │ 1 │                         │
              │  2. Dépose lettre│                           │
              ├───────────────►┌───┐                         │
              │                │ 2 │                         │
              │                ├───┤                         │
              │                │ 1 │                         │
              │                └───┘                         │
              │                                    3. Traite │
              │                ┌───┐◄──────────────────────┤
              │                │ 2 │              lettre 1  │
              │                └───┘                         │
              │                                    4. Traite │
              │                    ◄──────────────────────┤
              │                                   lettre 2  │
```

**Principe :** 
- Vous déposez vos lettres (messages) dans la boîte (queue)
- Le guichetier les traite dans l'ordre
- Si le guichetier est absent, les lettres attendent
- Quand il revient, il traite celles en attente

---

## Qu'est-ce que RabbitMQ ?

### Définition
**RabbitMQ** est un **message broker** open-source (courtier de messages) qui implémente le protocole AMQP (Advanced Message Queuing Protocol). Il gère l'envoi, le stockage et la livraison de messages entre applications.

### Architecture RabbitMQ

```
┌──────────────────────────────────────────────────────────────┐
│                        RabbitMQ                               │
│                                                               │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐           │
│  │ Producer │─────►│ Exchange │─────►│  Queue   │───►Consumer│
│  └──────────┘      └──────────┘      └──────────┘           │
│     (API            (routage)         (stockage)  (Billing)  │
│    Gateway)                                                  │
└──────────────────────────────────────────────────────────────┘
```

### Composants

| Composant | Rôle |
|-----------|------|
| **Producer** | Application qui envoie des messages |
| **Exchange** | Route les messages vers les queues appropriées |
| **Queue** | Stocke les messages en attente de traitement |
| **Consumer** | Application qui consomme (traite) les messages |
| **Binding** | Lien entre Exchange et Queue |

---

## Concepts Clés

### 1. Producer (Producteur)

Application qui **envoie** des messages à RabbitMQ.

```javascript
// Exemple : API Gateway envoie une commande
const order = {
  user_id: 20,
  number_of_items: 99,
  total_amount: 250
};

channel.sendToQueue('billing_queue', Buffer.from(JSON.stringify(order)));
console.log('✅ Message envoyé:', order);
```

### 2. Queue (File)

Stocke les messages **en ordre FIFO**.

```
┌─────────────────────────────────┐
│        billing_queue            │
├─────────────────────────────────┤
│ [Message 3] ← Dernier arrivé   │
│ [Message 2]                     │
│ [Message 1] ← Premier traité    │
└─────────────────────────────────┘
```

**Propriétés importantes :**
- **Durabilité** : Les messages survivent au redémarrage de RabbitMQ
- **Auto-delete** : Queue supprimée quand plus de consommateurs
- **Exclusive** : Queue privée à une connexion

### 3. Consumer (Consommateur)

Application qui **consomme** (traite) les messages.

```python
# Exemple : Billing Service traite les commandes
def callback(ch, method, properties, body):
    order = json.loads(body)
    print(f'📦 Reçu: {order}')
    
    # Traiter la commande
    save_to_database(order)
    
    # Acquitter le message (ACK)
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue='billing_queue', on_message_callback=callback)
channel.start_consuming()
```

### 4. Acknowledgment (Acquittement)

Le **ACK** confirme que le message a été traité avec succès.

```
┌──────────┐                ┌─────────┐                ┌──────────┐
│  Queue   │                │Consumer │                │   DB     │
└────┬─────┘                └────┬────┘                └────┬─────┘
     │  1. Envoie message       │                          │
     ├─────────────────────────►│                          │
     │                           │  2. Traite message       │
     │                           ├─────────────────────────►│
     │                           │                          │
     │  3. ACK (succès)         │                          │
     │◄─────────────────────────┤                          │
     │  4. Supprime message     │                          │
```

**Sans ACK :**
```
Si le consumer crash avant d'envoyer l'ACK,
RabbitMQ remet le message dans la queue → résilience! ✅
```

### 5. Durabilité

```javascript
// Queue durable : survit au redémarrage
channel.assertQueue('billing_queue', { durable: true });

// Message persistant
channel.sendToQueue('billing_queue', Buffer.from(data), {
  persistent: true  // ← Sauvegardé sur disque
});
```

---

## Patterns de Messaging

### 1. Work Queue (File de Travail)

Un message = un consommateur.

```
                           ┌─────────────┐
                           │   Queue     │
                           ├─────────────┤
Producer ──────────────►  │ [Message 1] │───► Consumer 1
                           │ [Message 2] │───► Consumer 2
                           │ [Message 3] │───► Consumer 1
                           └─────────────┘

• Répartition de charge
• Parallélisation du traitement
```

**Notre projet utilise ce pattern !**

### 2. Publish/Subscribe

Un message = tous les consommateurs.

```
                     ┌─────────────┐
Producer ──────────►│  Exchange   │
                     │  (fanout)   │
                     └──────┬──────┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
         ┌────▼───┐    ┌────▼───┐    ┌────▼───┐
         │Queue 1 │    │Queue 2 │    │Queue 3 │
         └────┬───┘    └────┬───┘    └────┬───┘
              │             │             │
         Consumer 1     Consumer 2    Consumer 3

• Tous reçoivent le même message
• Exemple : notifications
```

### 3. Routing

Messages routés selon une clé.

```
                     ┌─────────────┐
Producer ──────────►│  Exchange   │
  (routing_key)      │  (direct)   │
                     └──────┬──────┘
                            │
              ┌─────────────┼─────────────┐
              │ error       │ info        │
         ┌────▼───┐    ┌────▼───┐    ┌────▼───┐
         │Queue 1 │    │Queue 2 │    │Queue 3 │
         │ error  │    │  info  │    │warning │
         └────────┘    └────────┘    └────────┘

• Messages filtrés par type
```

---

## Avantages du Messaging

### 1. Découplage

```
Sans Queue (couplage fort) :
┌──────────┐    HTTP    ┌──────────┐
│  API     │──────────►│ Billing  │
│ Gateway  │           │ Service  │
└──────────┘           └──────────┘
    ▲                        │
    │                        │ ❌ Billing down?
    │ ❌ Attente bloquante   │    Gateway en erreur!
    └────────────────────────┘

Avec Queue (découplage) :
┌──────────┐           ┌─────────┐           ┌──────────┐
│  API     │──Message─►│RabbitMQ │──────────►│ Billing  │
│ Gateway  │           │ Queue   │           │ Service  │
└──────────┘           └─────────┘           └──────────┘
    ✅                      ✅                     ✅
Réponse immédiate    Stocke messages      Traite quand prêt
```

### 2. Résilience

```
Scenario : Billing Service crash
┌──────────┐           ┌─────────┐           ┌──────────┐
│  API     │──Message─►│RabbitMQ │     X     │ Billing  │
│ Gateway  │           │ [Msg 1] │           │ (DOWN)   │
│          │           │ [Msg 2] │           └──────────┘
│          │           │ [Msg 3] │
└──────────┘           └─────────┘
                            │
                            │ Billing redémarre
                            ▼
                       ┌──────────┐
                       │ Billing  │
                       │ (UP)     │◄── Traite messages en attente
                       └──────────┘

✅ Aucun message perdu!
```

### 3. Scalabilité

```
Charge faible :
┌─────────┐           ┌──────────┐
│RabbitMQ │──────────►│Consumer 1│
└─────────┘           └──────────┘

Charge élevée : Ajouter des consumers!
┌─────────┐           ┌──────────┐
│RabbitMQ │──────────►│Consumer 1│
│         │           ├──────────┤
│         │──────────►│Consumer 2│
│         │           ├──────────┤
│         │──────────►│Consumer 3│
└─────────┘           └──────────┘
```

### 4. Asynchronisme

```
Traitement synchrone (bloquant) :
Client ──► API ──► Traitement (5 secondes) ──► Réponse
        ⏱️ 5 secondes d'attente...

Traitement asynchrone (non-bloquant) :
Client ──► API ──► Queue ──► Réponse (immédiate)
        ⏱️ 100ms              │
                              └──► Traitement en arrière-plan
```

---

## RabbitMQ dans le Projet

### Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ POST /api/billing
       │ {user_id: 20, total_amount: 250}
       ▼
┌──────────────┐
│ API Gateway  │
└──────┬───────┘
       │ 1. Publie dans la queue
       ▼
┌──────────────────┐
│    RabbitMQ      │
│  billing_queue   │
│  ┌────────────┐  │
│  │ Message 1  │  │
│  └────────────┘  │
└──────┬───────────┘
       │ 2. Consomme le message
       ▼
┌──────────────┐
│ Billing App  │
│  (Consumer)  │
└──────┬───────┘
       │ 3. Sauvegarde en DB
       ▼
┌──────────────┐
│  Billing DB  │
└──────────────┘
```

### Configuration docker-compose.yml

```yaml
services:
  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    container_name: RabbitMQ
    environment:
      RABBITMQ_DEFAULT_USER: guest
      RABBITMQ_DEFAULT_PASS: guest
    ports:
      - "15672:15672"  # Interface web (optionnel en dev)
    expose:
      - "5672"         # Port AMQP
    networks:
      - backend-network
    restart: on-failure
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 30s
      timeout: 10s
      retries: 5
```

---

## Implémentation Pratique

### Producer (API Gateway - Node.js)

```javascript
const amqp = require('amqplib');

class RabbitMQProducer {
  constructor() {
    this.connection = null;
    this.channel = null;
  }

  async connect() {
    const RABBITMQ_HOST = process.env.RABBITMQ_HOST || 'localhost';
    const RABBITMQ_USER = process.env.RABBITMQ_USER || 'guest';
    const RABBITMQ_PASS = process.env.RABBITMQ_PASSWORD || 'guest';

    // Connexion à RabbitMQ
    this.connection = await amqp.connect(
      `amqp://${RABBITMQ_USER}:${RABBITMQ_PASS}@${RABBITMQ_HOST}:5672`
    );

    // Créer un channel
    this.channel = await this.connection.createChannel();

    // Déclarer la queue (durable = persistante)
    await this.channel.assertQueue('billing_queue', { durable: true });

    console.log('✅ Connecté à RabbitMQ');
  }

  async sendBillingOrder(orderData) {
    const message = JSON.stringify(orderData);

    // Envoyer le message
    this.channel.sendToQueue(
      'billing_queue',
      Buffer.from(message),
      { persistent: true }  // Message persistant
    );

    console.log('📤 Message envoyé:', orderData);
  }
}

// Route API
app.post('/api/billing', async (req, res) => {
  const { user_id, number_of_items, total_amount } = req.body;

  // Envoyer à RabbitMQ
  await rabbitProducer.sendBillingOrder({
    user_id,
    number_of_items,
    total_amount
  });

  // Réponse immédiate!
  res.status(200).json({ message: 'Order received' });
});
```

### Consumer (Billing App - Python)

```python
import pika
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

class RabbitMQConsumer:
    def __init__(self):
        # Connexion RabbitMQ
        host = os.environ.get('HOST', 'localhost')
        credentials = pika.PlainCredentials('guest', 'guest')
        parameters = pika.ConnectionParameters(host=host, credentials=credentials)
        
        self.connection = pika.BlockingConnection(parameters)
        self.channel = self.connection.channel()
        
        # Déclarer la queue
        self.channel.queue_declare(queue='billing_queue', durable=True)
        
        # Connexion DB
        db_url = os.environ.get('DB_URL')
        engine = create_engine(db_url)
        Session = sessionmaker(bind=engine)
        self.db_session = Session()
    
    def process_order(self, order_data):
        """Traite et insère une commande en DB"""
        try:
            new_order = Order(
                user_id=order_data['user_id'],
                number_of_items=order_data['number_of_items'],
                total_amount=order_data['total_amount']
            )
            
            self.db_session.add(new_order)
            self.db_session.commit()
            
            print(f'✅ Commande créée: {new_order.id}')
            return True
        except Exception as e:
            print(f'❌ Erreur: {e}')
            self.db_session.rollback()
            return False
    
    def callback(self, ch, method, properties, body):
        """Callback appelé pour chaque message"""
        try:
            # Décoder le message
            order_data = json.loads(body.decode('utf-8'))
            print(f'📦 Message reçu: {order_data}')
            
            # Traiter
            if self.process_order(order_data):
                # ACK : message traité avec succès
                ch.basic_ack(delivery_tag=method.delivery_tag)
            else:
                # NACK : requeue le message
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
        except Exception as e:
            print(f'❌ Erreur callback: {e}')
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    
    def start_consuming(self):
        """Démarre la consommation de messages"""
        # Préférer un message à la fois (QoS)
        self.channel.basic_qos(prefetch_count=1)
        
        # S'abonner à la queue
        self.channel.basic_consume(
            queue='billing_queue',
            on_message_callback=self.callback,
            auto_ack=False  # ACK manuel
        )
        
        print('🚀 En attente de commandes...')
        self.channel.start_consuming()

# Démarrage
if __name__ == '__main__':
    consumer = RabbitMQConsumer()
    consumer.start_consuming()
```

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce qu'une queue ?**

**Réponse :**
Une queue (file de messages) est une structure de données qui stocke temporairement des messages entre un producteur et un consommateur, selon le principe FIFO. Elle permet la communication asynchrone entre services.

---

> **Question : À quoi sert une queue ?**

**Réponse :**
Une queue sert à :
- **Découpler** les services (producteur et consommateur indépendants)
- **Assurer la résilience** (messages conservés si le consumer est down)
- **Permettre l'asynchronisme** (réponse immédiate au client)
- **Répartir la charge** (plusieurs consumers peuvent traiter en parallèle)

---

> **Question : Qu'est-ce que RabbitMQ ?**

**Réponse :**
RabbitMQ est un message broker open-source qui gère l'envoi, le stockage et la livraison de messages entre applications. Il implémente le protocole AMQP et permet la communication asynchrone entre microservices.

---

> **Test : Arrêter billing-app et envoyer un message**

```bash
# 1. Arrêter billing-app
docker stop billing-app

# 2. Envoyer un message via API Gateway
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id": 22, "number_of_items": 10, "total_amount": 50}'
# Résultat : 200 OK ✅

# 3. Redémarrer billing-app
docker start billing-app

# 4. Vérifier les logs
docker logs -f billing-app
# On voit le message traité! ✅
```

---

## 📚 Ressources

- [RabbitMQ Tutorials](https://www.rabbitmq.com/getstarted.html)
- [RabbitMQ Documentation](https://www.rabbitmq.com/documentation.html)
- [CloudAMQP - RabbitMQ for beginners](https://www.cloudamqp.com/blog/part1-rabbitmq-for-beginners-what-is-rabbitmq.html)

---

*Prochain chapitre : [08-API-GATEWAY.md](./08-API-GATEWAY.md) - API Gateway : Conception et Implémentation*
