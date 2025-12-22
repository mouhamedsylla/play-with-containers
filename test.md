# Tests cURL - API Gateway

## 🏥 Health Check

```bash
# Vérifier que le gateway est opérationnel
curl http://localhost:3000/health
```

**Réponse attendue :**
```json
{
  "status": "healthy",
  "uptime_seconds": 123.45,
  "environment": "production",
  "services": {
    "inventory": "http://inventory-api:8080",
    "rabbitmq": "rabbitmq"
  }
}
```

## 🎬 Inventory API (via Gateway)

### Lister tous les films
```bash
curl http://localhost:3000/api/movies
```

### Rechercher un film par titre
```bash
curl "http://localhost:3000/api/movies?title=Matrix"
```

### Récupérer un film spécifique
```bash
curl http://localhost:3000/api/movies/1
```

### Créer un nouveau film
```bash
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception",
    "description": "Un voleur qui s'\''infiltre dans les rêves pour voler des secrets"
  }'
```

**Réponse attendue (201 Created) :**
```json
{
  "id": 42,
  "title": "Inception",
  "description": "Un voleur qui s'infiltre dans les rêves pour voler des secrets"
}
```

### Mettre à jour un film
```bash
curl -X PUT http://localhost:3000/api/movies/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception - Version Director'\''s Cut",
    "description": "Description mise à jour"
  }'
```

### Supprimer un film
```bash
curl -X DELETE http://localhost:3000/api/movies/1
```

**Réponse attendue (200 OK) :**
```json
{
  "message": "Film supprimé"
}
```

### Supprimer tous les films
```bash
curl -X DELETE http://localhost:3000/api/movies
```

**Réponse attendue (200 OK) :**
```json
{
  "message": "15 films supprimés"
}
```

## 💰 Billing API (via RabbitMQ)

### Créer une commande (envoi asynchrone vers RabbitMQ)
```bash
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "number_of_items": 3,
    "total_amount": 45.99
  }'
```

**Réponse attendue (202 Accepted) :**
```json
{
  "message": "Billing order received and queued for processing",
  "order": {
    "user_id": "user123",
    "number_of_items": 3,
    "total_amount": 45.99
  },
  "status": "queued"
}
```

**⚠️ Champs obligatoires :**
- `user_id` (string)
- `number_of_items` (number > 0)
- `total_amount` (number > 0)

## � Tests d'erreur

### Erreur 400 - Champs manquants (billing)
```bash
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123"
  }'
```

**Réponse :**
```json
{
  "error": "Bad Request",
  "message": "Missing required fields: number_of_items, total_amount",
  "received": {"user_id": "user123"}
}
```

### Erreur 400 - Champs manquants (movie)
```bash
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test"
  }'
```

**Réponse :**
```json
{
  "errors": {
    "description": ["Missing data for required field."]
  }
}
```

### Erreur 404 - Film non trouvé
```bash
curl http://localhost:3000/api/movies/9999
```

**Réponse :**
```json
{
  "error": "Film non trouvé"
}
```

## 🐰 RabbitMQ Management UI

```bash
# Accéder à l'interface de gestion RabbitMQ
open http://localhost:15672
# Login: guest / guest
```

## 🔍 Logs et Debug

### Vérifier l'état des containers
```bash
docker-compose ps
```

### Vérifier les logs du gateway
```bash
docker-compose logs -f api-gateway
```

### Vérifier les logs de billing (consumer RabbitMQ)
```bash
docker-compose logs -f billing-api
```

### Vérifier les logs d'inventory
```bash
docker-compose logs -f inventory-api
```

## 📊 Tests de charge

### Envoyer plusieurs commandes de billing
```bash
for i in {1..10}; do
  curl -X POST http://localhost:3000/api/billing \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": \"user$i\", \"number_of_items\": $i, \"total_amount\": $((10 + i * 5))}"
  echo ""
done
```

### Créer plusieurs films
```bash
for i in {1..5}; do
  curl -X POST http://localhost:3000/api/movies \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Film Test $i\", \"description\": \"Description du film $i\"}"
  echo ""
done
```

## 🛠️ Debug Database

### Vérifier la base de données inventory
```bash
docker exec -it inventory-db psql -U inventory_user -d inventory_db -c "SELECT * FROM movies;"
```

### Vérifier la base de données billing
```bash
docker exec -it billing-db psql -U billing_user -d billing_db -c "SELECT * FROM orders;"
```

### Compter les films
```bash
docker exec -it inventory-db psql -U inventory_user -d inventory_db -c "SELECT COUNT(*) FROM movies;"
```

### Compter les commandes
```bash
docker exec -it billing-db psql -U billing_user -d billing_db -c "SELECT COUNT(*) FROM orders;"
```

## 🚀 Workflow de test complet

```bash
# 1. Vérifier que tout fonctionne
curl http://localhost:3000/health

# 2. Créer quelques films
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{"title": "Matrix", "description": "Neo découvre la vérité"}'

# 3. Lister les films
curl http://localhost:3000/api/movies

# 4. Créer une commande
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id": "john_doe", "number_of_items": 2, "total_amount": 29.99}'

# 5. Vérifier dans les logs que billing-api a traité la commande
docker-compose logs billing-api | tail -n 20
```
