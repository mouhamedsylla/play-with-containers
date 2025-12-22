# 🐳 Conteneurs et Docker : Les Fondamentaux

## Table des Matières
1. [Qu'est-ce qu'un Conteneur ?](#quest-ce-quun-conteneur-)
2. [Conteneurs vs Machines Virtuelles](#conteneurs-vs-machines-virtuelles)
3. [Qu'est-ce que Docker ?](#quest-ce-que-docker-)
4. [Architecture Docker](#architecture-docker)
5. [Concepts Clés](#concepts-clés)
6. [Commandes Essentielles](#commandes-essentielles)

---

## Qu'est-ce qu'un Conteneur ?

### Définition
Un **conteneur** est une unité logicielle standardisée qui empaquette le code d'une application avec toutes ses dépendances (bibliothèques, fichiers de configuration, runtime) pour que l'application s'exécute de manière fiable et identique dans différents environnements.

### Analogie
Pensez à un **conteneur maritime** 🚢 :
- Il peut contenir n'importe quoi (meubles, électronique, nourriture)
- Il est standardisé (même format partout dans le monde)
- Il peut être transporté par bateau, train, camion sans modifier son contenu
- Le contenu est isolé et protégé

De la même manière, un conteneur Docker :
- Contient votre application et ses dépendances
- Fonctionne de la même façon sur votre PC, un serveur, ou le cloud
- Est isolé des autres conteneurs et du système hôte

### Avantages des Conteneurs

| Avantage | Description |
|----------|-------------|
| **Portabilité** | "Ça marche sur ma machine" → Ça marche PARTOUT |
| **Isolation** | Chaque conteneur est isolé (pas de conflits de dépendances) |
| **Légèreté** | Partage le kernel de l'hôte (pas de OS complet à charger) |
| **Rapidité** | Démarrage en secondes (vs minutes pour une VM) |
| **Scalabilité** | Facile à répliquer pour gérer plus de charge |
| **Reproductibilité** | Même environnement en dev, test, et production |

---

## Conteneurs vs Machines Virtuelles

### Schéma Comparatif

```
        MACHINE VIRTUELLE                         CONTENEUR
┌─────────────────────────────┐      ┌─────────────────────────────┐
│      Application A          │      │      Application A          │
├─────────────────────────────┤      ├─────────────────────────────┤
│    Bins/Libraries           │      │    Bins/Libraries           │
├─────────────────────────────┤      ├─────────────────────────────┤
│    Guest OS (Ubuntu)        │      │                             │
├─────────────────────────────┤      │    Docker Engine            │
│      Application B          │      │                             │
├─────────────────────────────┤      ├─────────────────────────────┤
│    Bins/Libraries           │      │      Application B          │
├─────────────────────────────┤      ├─────────────────────────────┤
│    Guest OS (CentOS)        │      │    Bins/Libraries           │
├─────────────────────────────┤      ├─────────────────────────────┤
│       Hypervisor            │      │    Docker Engine            │
├─────────────────────────────┤      ├─────────────────────────────┤
│       Host OS               │      │       Host OS               │
├─────────────────────────────┤      ├─────────────────────────────┤
│      Infrastructure         │      │      Infrastructure         │
└─────────────────────────────┘      └─────────────────────────────┘

     Chaque VM a son propre OS          Conteneurs partagent l'OS
         (lourd, lent)                    (léger, rapide)
```

### Tableau Comparatif

| Critère | Machine Virtuelle | Conteneur |
|---------|-------------------|-----------|
| **Taille** | Plusieurs Go | Mo à quelques centaines de Mo |
| **Démarrage** | Minutes | Secondes |
| **Performance** | Overhead de virtualisation | Quasi-native |
| **Isolation** | Complète (OS séparé) | Au niveau du processus |
| **Portabilité** | Dépend de l'hyperviseur | Très portable |
| **Ressources** | CPU/RAM dédiées | Partage des ressources |
| **Cas d'usage** | OS différents, isolation forte | Microservices, CI/CD |

### Quand utiliser quoi ?

**Utilisez une VM quand :**
- Vous avez besoin d'un OS différent (Windows sur Linux)
- Vous avez besoin d'une isolation totale (sécurité critique)
- Vous exécutez des applications legacy qui nécessitent un OS complet

**Utilisez un Conteneur quand :**
- Vous développez des microservices
- Vous voulez un déploiement rapide et reproductible
- Vous avez besoin de scalabilité horizontale
- Vous faites du CI/CD

---

## Qu'est-ce que Docker ?

### Définition
**Docker** est une plateforme open-source qui automatise le déploiement d'applications dans des conteneurs logiciels. C'est l'implémentation la plus populaire de la technologie des conteneurs.

### Composants Docker

```
┌────────────────────────────────────────────────────────────┐
│                      Docker CLI                             │
│                   (docker run, build...)                    │
└─────────────────────────┬──────────────────────────────────┘
                          │ REST API
┌─────────────────────────▼──────────────────────────────────┐
│                    Docker Daemon                            │
│                     (dockerd)                               │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │   Images     │ │  Containers  │ │   Networks   │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│  ┌──────────────┐ ┌──────────────┐                         │
│  │   Volumes    │ │   Plugins    │                         │
│  └──────────────┘ └──────────────┘                         │
└────────────────────────────────────────────────────────────┘
```

### Docker Engine
Le **Docker Engine** est composé de :
1. **Docker Daemon** (`dockerd`) : Service en arrière-plan qui gère les objets Docker
2. **REST API** : Interface de communication avec le daemon
3. **Docker CLI** : Interface en ligne de commande pour interagir avec Docker

---

## Architecture Docker

### Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────────┐
│                          CLIENT                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  docker build    docker pull    docker run              │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                      DOCKER HOST                                 │
│  ┌────────────────────────────────────────────────────────┐     │
│  │                   Docker Daemon                         │     │
│  │  ┌──────────────────┐    ┌──────────────────┐          │     │
│  │  │    Containers    │    │     Images       │          │     │
│  │  │ ┌────┐ ┌────┐   │    │ ┌────┐ ┌────┐   │          │     │
│  │  │ │ C1 │ │ C2 │   │    │ │ I1 │ │ I2 │   │          │     │
│  │  │ └────┘ └────┘   │    │ └────┘ └────┘   │          │     │
│  │  └──────────────────┘    └──────────────────┘          │     │
│  └────────────────────────────────────────────────────────┘     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                        REGISTRY                                  │
│  ┌────────────────────────────────────────────────────────┐     │
│  │   Docker Hub    │    Private Registry    │    GCR      │     │
│  └────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────┘
```

---

## Concepts Clés

### 1. Image Docker
- **Template en lecture seule** pour créer des conteneurs
- Contient l'OS de base, les dépendances, le code
- Construite à partir d'un **Dockerfile**
- Composée de **layers** (couches) empilées

```
┌─────────────────────────┐
│   Layer 4: CMD          │  ← Commande de démarrage
├─────────────────────────┤
│   Layer 3: COPY app     │  ← Votre code
├─────────────────────────┤
│   Layer 2: pip install  │  ← Dépendances
├─────────────────────────┤
│   Layer 1: python:3.11  │  ← Image de base
└─────────────────────────┘
```

### 2. Conteneur Docker
- **Instance en cours d'exécution** d'une image
- Ajoute une couche inscriptible au-dessus de l'image
- Isolé des autres conteneurs et du système hôte
- Éphémère par défaut (les données sont perdues à la suppression)

### 3. Dockerfile
- Fichier texte avec les instructions pour construire une image
- Chaque instruction crée une nouvelle layer

### 4. Registry
- Dépôt pour stocker et distribuer les images Docker
- **Docker Hub** : Registry public par défaut
- On peut avoir des registries privés

---

## Commandes Essentielles

### Gestion des Images

```bash
# Lister les images locales
docker images

# Télécharger une image
docker pull python:3.11-alpine

# Construire une image depuis un Dockerfile
docker build -t mon-app:1.0 .

# Supprimer une image
docker rmi mon-app:1.0

# Supprimer les images non utilisées
docker image prune
```

### Gestion des Conteneurs

```bash
# Lancer un conteneur
docker run -d --name mon-conteneur -p 8080:8080 mon-app:1.0

# Lister les conteneurs en cours
docker ps

# Lister tous les conteneurs (y compris arrêtés)
docker ps -a

# Arrêter un conteneur
docker stop mon-conteneur

# Démarrer un conteneur arrêté
docker start mon-conteneur

# Supprimer un conteneur
docker rm mon-conteneur

# Voir les logs d'un conteneur
docker logs -f mon-conteneur

# Exécuter une commande dans un conteneur
docker exec -it mon-conteneur /bin/sh

# Inspecter un conteneur
docker inspect mon-conteneur
```

### Options importantes de `docker run`

| Option | Description | Exemple |
|--------|-------------|---------|
| `-d` | Mode détaché (arrière-plan) | `docker run -d nginx` |
| `-p` | Mapper les ports | `-p 8080:80` (hôte:conteneur) |
| `--name` | Nommer le conteneur | `--name mon-app` |
| `-e` | Variable d'environnement | `-e DB_HOST=localhost` |
| `-v` | Monter un volume | `-v /data:/app/data` |
| `--network` | Réseau Docker | `--network mon-reseau` |
| `--restart` | Politique de redémarrage | `--restart on-failure` |
| `-it` | Mode interactif + TTY | `docker run -it alpine sh` |

---

## 🎯 Points Clés pour l'Audit

> **Question : Qu'est-ce qu'un conteneur et quels sont ses avantages ?**

**Réponse :**
Un conteneur est une unité logicielle qui empaquette le code et toutes ses dépendances pour que l'application s'exécute de manière fiable dans différents environnements. 

Avantages :
- **Portabilité** : Fonctionne partout de la même façon
- **Légèreté** : Partage le kernel de l'hôte, démarrage en secondes
- **Isolation** : Chaque conteneur est isolé des autres
- **Reproductibilité** : Environnement identique en dev/test/prod

---

> **Question : Quelle est la différence entre conteneurs et machines virtuelles ?**

**Réponse :**
- **VM** : Virtualise le matériel complet, chaque VM a son propre OS (lourd, Go de taille, minutes au démarrage)
- **Conteneur** : Virtualise au niveau de l'OS, partage le kernel de l'hôte (léger, Mo de taille, secondes au démarrage)

Les conteneurs sont plus adaptés aux microservices et au déploiement rapide, les VMs sont préférées quand on a besoin d'OS différents ou d'isolation totale.

---

> **Question : Qu'est-ce que Docker et à quoi sert-il ?**

**Réponse :**
Docker est une plateforme open-source qui permet de créer, déployer et exécuter des applications dans des conteneurs. Il sert à :
- Standardiser les environnements de développement
- Faciliter le déploiement des applications
- Permettre l'isolation des services
- Améliorer la scalabilité et la portabilité

---

## 📚 Ressources Complémentaires

- [Documentation officielle Docker](https://docs.docker.com/)
- [Docker Get Started](https://docs.docker.com/get-started/)
- [Play with Docker](https://labs.play-with-docker.com/) - Environnement de test en ligne

---

*Prochain chapitre : [02-DOCKERFILE-AVANCE.md](./02-DOCKERFILE-AVANCE.md) - Dockerfile : Bonnes Pratiques et Optimisation*
