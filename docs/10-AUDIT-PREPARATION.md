# 📝 Préparation à l'Audit : Questions & Réponses

## Table des Matières
1. [Questions Théoriques](#questions-théoriques)
2. [Questions Techniques](#questions-techniques)
3. [Démonstrations Pratiques](#démonstrations-pratiques)
4. [Checklist Finale](#checklist-finale)

---

## Questions Théoriques

### Concepts de Base

#### Q1 : Qu'est-ce qu'un conteneur et quels sont ses avantages ?

**Réponse :**
Un conteneur est une unité logicielle qui empaquette le code d'une application avec toutes ses dépendances pour qu'elle s'exécute de manière fiable dans différents environnements.

**Avantages :**
- **Portabilité** : Fonctionne de manière identique partout (dev, test, prod)
- **Légèreté** : Partage le kernel de l'hôte, démarrage en secondes
- **Isolation** : Chaque conteneur est isolé des autres
- **Reproductibilité** : Environnement identique à chaque déploiement
- **Scalabilité** : Facile de créer plusieurs instances

---

#### Q2 : Quelle est la différence entre conteneurs et machines virtuelles ?

**Réponse :**

| Aspect | Conteneur | Machine Virtuelle |
|--------|-----------|-------------------|
| **OS** | Partage le kernel de l'hôte | OS complet par VM |
| **Taille** | Mo à quelques centaines de Mo | Plusieurs Go |
| **Démarrage** | Secondes | Minutes |
| **Performance** | Quasi-native | Overhead de virtualisation |
| **Isolation** | Au niveau processus | Complète (hardware virtualisé) |

**En résumé :**
- **Conteneurs** : Légers, rapides, partagent l'OS
- **VMs** : Lourdes, isolation complète, OS séparés

---

#### Q3 : Qu'est-ce que Docker et à quoi sert-il ?

**Réponse :**
Docker est une plateforme open-source qui permet de créer, déployer et exécuter des applications dans des conteneurs.

**À quoi sert Docker :**
- Standardiser les environnements de développement
- Faciliter le déploiement des applications
- Permettre l'isolation des services
- Améliorer la portabilité et la scalabilité
- Simplifier la gestion des dépendances

---

### Architecture Microservices

#### Q4 : Qu'est-ce qu'une architecture microservices ?

**Réponse :**
Une architecture microservices est un style architectural où une application est composée de petits services indépendants, chacun exécutant un processus métier spécifique.

**Caractéristiques :**
- Chaque service est **déployable indépendamment**
- Chaque service a **sa propre base de données**
- Communication via **APIs** (HTTP ou messages)
- Chaque service peut utiliser **sa propre technologie**

---

#### Q5 : Pourquoi utilise-t-on une architecture microservices ?

**Réponse :**

**Avantages :**
- **Scalabilité indépendante** : On peut scaler uniquement les services nécessaires
- **Déploiement indépendant** : Déployer un service sans toucher aux autres
- **Flexibilité technologique** : Chaque service peut utiliser la meilleure stack
- **Isolation des pannes** : Une erreur dans un service n'affecte pas les autres
- **Équipes autonomes** : Chaque équipe peut travailler indépendamment

**Inconvénients :**
- Complexité réseau et orchestration
- Monitoring plus complexe
- Tests d'intégration plus difficiles

---

### RabbitMQ et Queues

#### Q6 : Qu'est-ce qu'une queue et à quoi sert-elle ?

**Réponse :**
Une **queue** (file de messages) est une structure de données qui stocke temporairement des messages entre un producteur (qui envoie) et un consommateur (qui reçoit), selon le principe FIFO (First In, First Out).

**À quoi sert une queue :**
- **Découplage** : Producteur et consommateur sont indépendants
- **Résilience** : Messages conservés si le consommateur est indisponible
- **Asynchronisme** : Réponse immédiate au client, traitement en arrière-plan
- **Répartition de charge** : Plusieurs consommateurs peuvent traiter en parallèle

---

#### Q7 : Qu'est-ce que RabbitMQ ?

**Réponse :**
RabbitMQ est un **message broker** (courtier de messages) open-source qui gère l'envoi, le stockage et la livraison de messages entre applications. Il implémente le protocole AMQP.

**Rôle dans le projet :**
- L'API Gateway envoie les commandes de billing dans la queue
- Le service billing-app consomme les messages et les traite
- Si billing-app est down, les messages sont conservés dans la queue

---

### Docker Avancé

#### Q8 : Qu'est-ce qu'un Dockerfile ?

**Réponse :**
Un Dockerfile est un fichier texte contenant les instructions pour construire une image Docker. Il définit :
- L'image de base (FROM)
- Les dépendances à installer (RUN)
- Les fichiers à copier (COPY)
- Les variables d'environnement (ENV)
- La commande de démarrage (CMD)

---

#### Q9 : Expliquez les instructions utilisées dans votre Dockerfile.

**Réponse :**

```dockerfile
# Image de base Alpine (légère)
FROM python:3.11-alpine3.18 AS builder

# Répertoire de travail
WORKDIR /app

# Installation des outils de compilation
RUN apk add --no-cache gcc musl-dev

# Copie et installation des dépendances (optimisation du cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Image finale (sans outils de compilation)
FROM python:3.11-alpine3.18

# Copie de l'environnement virtuel du builder
COPY --from=builder /opt/venv /opt/venv

# Création d'un utilisateur non-root (sécurité)
RUN adduser -D appuser
USER appuser

# Copie du code source
COPY . .

# Port exposé (documentation)
EXPOSE 8080

# Healthcheck (vérification de santé)
HEALTHCHECK CMD curl -f http://localhost:8080/health || exit 1

# Commande de démarrage
CMD ["python", "run.py"]
```

---

#### Q10 : Qu'est-ce qu'un volume Docker ?

**Réponse :**
Un volume Docker est un mécanisme de persistance des données géré par Docker. Il permet de stocker des données **en dehors du système de fichiers du conteneur**.

**Avantages :**
- Les données survivent à la suppression du conteneur
- Meilleure performance que les bind mounts
- Gestion simplifiée par Docker
- Partage de données entre conteneurs

---

#### Q11 : Pourquoi utilise-t-on les volumes Docker ?

**Réponse :**
- **Persistance** : Conserver les données des bases de données
- **Logs** : Accéder aux logs depuis l'hôte
- **Configuration** : Partager des fichiers de config
- **Performance** : Optimisé par Docker pour les I/O

---

#### Q12 : Qu'est-ce que le réseau Docker ?

**Réponse :**
Le réseau Docker permet aux conteneurs de communiquer entre eux et avec l'extérieur. Il fournit :
- **Isolation réseau** : Séparer les environnements
- **Découverte de services** : Résolution DNS automatique par nom
- **Sécurité** : Contrôler qui communique avec qui

---

#### Q13 : Pourquoi utilise-t-on le réseau Docker ?

**Réponse :**
- **Communication simplifiée** : Les conteneurs se trouvent par leur nom (pas besoin d'IPs)
- **Isolation** : Séparer les services par réseau (frontend vs backend)
- **Sécurité** : Contrôler l'accès entre services
- **Portabilité** : Configuration déclarative, fonctionne partout

---

#### Q14 : Qu'est-ce qu'une image Docker ?

**Réponse :**
Une image Docker est un **template en lecture seule** pour créer des conteneurs. Elle contient :
- L'OS de base (Alpine, Debian)
- Les dépendances (bibliothèques, packages)
- Le code de l'application
- Les configurations

**Composée de layers** : Chaque instruction Dockerfile crée une layer.

---

#### Q15 : Pourquoi utilise-t-on les images Docker ?

**Réponse :**
- **Reproductibilité** : Même image = même environnement
- **Partage** : Distribuer l'application facilement
- **Versioning** : Taguer les versions (v1.0, v1.1)
- **Cache** : Réutilisation des layers pour des builds rapides

---

## Questions Techniques

### Vérification de la Configuration

#### Q16 : Tous les fichiers requis sont-ils présents ?

**Démonstration :**
```bash
ls -la
# Doit afficher :
# - README.md
# - docker-compose.yml
# - .env.example
# - .gitignore
# - Dossiers : inventory-api/, billing-api/, api-gateway/
```

---

#### Q17 : Le fichier .env est-il exclu de Git ?

**Démonstration :**
```bash
# Vérifier .gitignore
cat .gitignore | grep .env
# Doit afficher : .env

# Vérifier qu'il n'a jamais été commité
git log --all --full-history -- .env
# Doit être vide

# Vérifier le statut Git
git status
# .env ne doit PAS apparaître
```

---

#### Q18 : Tous les fichiers sont-ils propres de credentials ?

**Démonstration :**
```bash
# Rechercher des patterns suspects
grep -r "password=" --include="*.yml" --include="*.py" --include="*.js"
# Ne doit montrer que des variables ${PASSWORD}, pas de valeurs en dur

# Vérifier les Dockerfiles
grep -r "ENV.*PASSWORD" **/Dockerfile
# Ne doit rien trouver
```

---

### Vérification de l'Infrastructure

#### Q19 : L'architecture reflète-t-elle celle imposée par le sujet ?

**Démonstration :**
```bash
docker-compose ps
# Doit afficher 6 services :
# - inventory-database
# - inventory-app
# - billing-database
# - billing-app
# - RabbitMQ
# - api-gateway-app
```

**Expliquer l'architecture :**
```
Client → API Gateway (port 3000)
         ├─► Inventory Service ─► Inventory DB
         └─► RabbitMQ ─► Billing Service ─► Billing DB
```

---

#### Q20 : L'infrastructure démarre-t-elle correctement ?

**Démonstration :**
```bash
# Démarrer
docker-compose up -d

# Vérifier que tous sont "Up"
docker-compose ps

# Vérifier les health checks
docker ps
# Tous doivent afficher "(healthy)" ou "Up"

# Vérifier les logs
docker-compose logs | grep -i error
# Ne doit pas afficher d'erreurs critiques
```

---

### Vérification des Dockerfiles

#### Q21 : Y a-t-il un Dockerfile pour chaque service ?

**Démonstration :**
```bash
find . -name "Dockerfile"
# Doit afficher :
# ./inventory-api/Dockerfile
# ./billing-api/Dockerfile
# ./api-gateway/Dockerfile
```

---

#### Q22 : Tous les Dockerfiles sont-ils basés sur Debian ou Alpine ?

**Démonstration :**
```bash
# Vérifier chaque Dockerfile
grep "^FROM" */Dockerfile

# Résultat attendu :
# inventory-api/Dockerfile:FROM python:3.11-alpine3.18
# billing-api/Dockerfile:FROM python:3.11-alpine3.18
# api-gateway/Dockerfile:FROM node:20-alpine3.18
```

---

#### Q23 : Les Dockerfiles sont-ils exempts de données sensibles ?

**Démonstration :**
```bash
grep -E "PASSWORD|SECRET|KEY" */Dockerfile
# Ne doit afficher que des variables d'environnement, pas de valeurs

# Exemple de ce qu'on ne doit PAS voir :
# ENV DB_PASSWORD=admin123  ← DANGEREUX!
```

---

### Vérification des Conteneurs

#### Q24 : Tous les conteneurs ont-ils la bonne configuration ?

**Démonstration :**
```bash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'

# Vérifier :
# - inventory-database : postgres, 5432/tcp (pas exposé!)
# - inventory-app : inventory-app, 8080/tcp
# - billing-database : postgres, 5432/tcp
# - billing-app : billing-app, 8080/tcp
# - RabbitMQ : rabbitmq, 5672/tcp
# - api-gateway-app : api-gateway-app, 0.0.0.0:3000->3000/tcp
```

---

#### Q25 : Les conteneurs sont-ils configurés pour redémarrer en cas de panne ?

**Démonstration :**
```bash
# Vérifier la politique de redémarrage
docker inspect -f "{{ .HostConfig.RestartPolicy }}" inventory-app
# Résultat attendu : {on-failure 0}

# Tester le redémarrage
docker kill inventory-app
sleep 5
docker ps | grep inventory-app
# Doit afficher "Up X seconds" (redémarré automatiquement)
```

---

### Vérification des Volumes

#### Q26 : Les volumes ont-ils la bonne configuration ?

**Démonstration :**
```bash
docker volume ls
# Doit afficher :
# - play-with-containers_inventory-database
# - play-with-containers_billing-database
# - play-with-containers_api-gateway-app

# Inspecter un volume
docker volume inspect play-with-containers_inventory-database

# Vérifier que les données persistent
docker exec inventory-database ls -lah /var/lib/postgresql/data
```

---

### Vérification du Réseau

#### Q27 : La connexion à l'API Gateway est-elle la seule exposée ?

**Démonstration :**
```bash
# Vérifier les ports exposés
docker ps --format 'table {{.Names}}\t{{.Ports}}'

# Seul api-gateway doit avoir 0.0.0.0:3000->3000
# Les autres services doivent avoir uniquement des ports internes (5432/tcp, 8080/tcp)

# Tester l'accès externe
curl http://localhost:3000/api/movies  # ✅ Fonctionne
curl http://localhost:8080/api/movies  # ❌ Connection refused
```

---

### Vérification des Images

#### Q28 : Y a-t-il une image Docker pour chaque service avec le même nom ?

**Démonstration :**
```bash
docker images | grep -E "inventory-app|billing-app|api-gateway-app"
# Doit afficher :
# inventory-app
# billing-app
# api-gateway-app
```

---

## Démonstrations Pratiques

### Test des Endpoints Inventory

#### Q29 : POST /api/movies fonctionne-t-il ?

**Démonstration :**
```bash
curl -X POST http://localhost:3000/api/movies \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Movie","description":"Test description"}'

# Résultat attendu : 200 OK + données du film créé
```

---

#### Q30 : GET /api/movies fonctionne-t-il ?

**Démonstration :**
```bash
curl http://localhost:3000/api/movies

# Résultat attendu : 200 OK + liste des films (incluant celui créé au test précédent)
```

---

### Test des Endpoints Billing

#### Q31 : POST /api/billing fonctionne-t-il ?

**Démonstration :**
```bash
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":20,"number_of_items":99,"total_amount":250}'

# Résultat attendu : 200 OK
```

---

#### Q32 : Le système fonctionne-t-il même si billing-app est arrêté ?

**Démonstration :**
```bash
# 1. Arrêter billing-app
docker stop billing-app

# 2. Envoyer une commande
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":22,"number_of_items":10,"total_amount":50}'

# Résultat attendu : 200 OK (réponse immédiate!)

# 3. Redémarrer billing-app
docker start billing-app

# 4. Vérifier les logs
docker logs -f billing-app
# On doit voir le message traité : "📦 Message reçu: ..."
```

---

## Checklist Finale

### 📋 Avant l'Audit

#### Documentation
- [ ] README.md complet (prérequis, setup, utilisation)
- [ ] .env.example fourni
- [ ] Documentation dans docs/ (optionnel mais recommandé)

#### Sécurité
- [ ] .env dans .gitignore
- [ ] Aucun credential en dur dans le code
- [ ] Tous les services utilisent un utilisateur non-root
- [ ] Images avec versions spécifiques

#### Docker
- [ ] Dockerfiles optimisés (multi-stage)
- [ ] .dockerignore configuré
- [ ] Health checks définis
- [ ] Restart policy = on-failure

#### Infrastructure
- [ ] 6 services (2 DB, 2 apps, 1 gateway, 1 RabbitMQ)
- [ ] 3 volumes (inventory-db, billing-db, api-gateway-logs)
- [ ] 1 réseau (backend-network)
- [ ] Seul api-gateway exposé (port 3000)

#### Fonctionnalités
- [ ] docker-compose up démarre tout
- [ ] GET /api/movies fonctionne
- [ ] POST /api/movies fonctionne
- [ ] POST /api/billing fonctionne
- [ ] Messages persistés si billing-app down

---

### 🎯 Commandes Rapides pour l'Audit

```bash
# Démarrer tout
docker-compose up -d

# Vérifier que tout tourne
docker-compose ps

# Test rapide inventory
curl http://localhost:3000/api/movies

# Test rapide billing
curl -X POST http://localhost:3000/api/billing \
  -H "Content-Type: application/json" \
  -d '{"user_id":1,"number_of_items":5,"total_amount":100}'

# Vérifier les volumes
docker volume ls

# Vérifier les restart policies
docker inspect --format '{{.Name}} - {{.HostConfig.RestartPolicy.Name}}' $(docker ps -q)

# Vérifier que seul api-gateway est exposé
docker ps --format 'table {{.Names}}\t{{.Ports}}'

# Nettoyer
docker-compose down -v
```

---

## 🎓 Conseils pour l'Audit

### Préparation

1. **Testez tout avant** : Lancez tous les tests pour être sûr que tout fonctionne
2. **Connaissez vos fichiers** : Sachez où se trouve chaque configuration
3. **Expliquez en termes simples** : Vulgarisez les concepts techniques
4. **Montrez votre compréhension** : Ne récitez pas, expliquez avec vos mots

### Pendant l'Audit

1. **Soyez clair et concis** : Répondez directement aux questions
2. **Montrez, ne dites pas** : Faites des démos en direct
3. **Soyez honnête** : Si vous ne savez pas, dites-le et expliquez comment vous trouveriez la réponse
4. **Gardez votre calme** : Si quelque chose ne marche pas, dé buggez calmement

### Questions Pièges Possibles

**Q : Pourquoi ne pas tout mettre dans un seul conteneur ?**
- Scalabilité limitée, déploiement tout-ou-rien, couplage fort

**Q : Pourquoi RabbitMQ et pas appeler directement billing-app ?**
- Résilience, découplage, asynchronisme, répartition de charge

**Q : Pourquoi des volumes et pas juste sauvegarder dans le conteneur ?**
- Les données seraient perdues à la suppression du conteneur

**Q : Pourquoi un utilisateur non-root ?**
- Sécurité : limiter les dégâts en cas de compromission

---

## 📚 Ressources de Révision

- [01-CONTAINERS-BASICS.md](./01-CONTAINERS-BASICS.md)
- [02-DOCKERFILE-AVANCE.md](./02-DOCKERFILE-AVANCE.md)
- [03-DOCKER-COMPOSE.md](./03-DOCKER-COMPOSE.md)
- [04-DOCKER-NETWORK.md](./04-DOCKER-NETWORK.md)
- [05-DOCKER-VOLUMES.md](./05-DOCKER-VOLUMES.md)
- [06-MICROSERVICES.md](./06-MICROSERVICES.md)
- [07-RABBITMQ-QUEUES.md](./07-RABBITMQ-QUEUES.md)
- [08-API-GATEWAY.md](./08-API-GATEWAY.md)
- [09-SECURITE-BEST-PRACTICES.md](./09-SECURITE-BEST-PRACTICES.md)

---

**Bonne chance pour votre audit ! 🚀**

*Vous êtes maintenant prêt à démontrer votre maîtrise de Docker et des microservices !*
