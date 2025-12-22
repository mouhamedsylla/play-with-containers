# PostgreSQL - Bonnes Pratiques et Concepts Essentiels

Guide complet pour maîtriser PostgreSQL dans un environnement de production.

---

## 📚 Table des Matières

1. [Gestion des Utilisateurs et Rôles](#1-gestion-des-utilisateurs-et-rôles)
2. [Permissions et Privilèges](#2-permissions-et-privilèges)
3. [Index et Optimisation](#3-index-et-optimisation)
4. [Schémas et Organisation](#4-schémas-et-organisation)
5. [Transactions et ACID](#5-transactions-et-acid)
6. [Connexions et Pools](#6-connexions-et-pools)
7. [Performances et Monitoring](#7-performances-et-monitoring)
8. [Sauvegardes et Restauration](#8-sauvegardes-et-restauration)
9. [Sécurité](#9-sécurité)
10. [Migrations](#10-migrations)

---

## 1. Gestion des Utilisateurs et Rôles

### 🔐 Principe de Moindre Privilège

**Règle d'or** : Chaque application doit avoir son propre utilisateur avec UNIQUEMENT les permissions nécessaires.

```sql
-- ❌ MAUVAIS : Utiliser le superuser postgres
DATABASE_USER=postgres  -- Tous les pouvoirs, dangereux !

-- ✅ BON : Créer un utilisateur dédié par service
CREATE USER inventory_user WITH PASSWORD 'strong_password';
CREATE USER billing_user WITH PASSWORD 'another_strong_password';
```

### 👥 Types d'Utilisateurs

| Type | Usage | Permissions |
|------|-------|-------------|
| **postgres** | Superuser | Tout (création DB, users, etc.) |
| **app_user** | Application | CRUD sur ses tables uniquement |
| **readonly_user** | Analytics | SELECT uniquement |
| **backup_user** | Sauvegardes | pg_dump, pas de modification |

### 📝 Exemple Complet

```sql
-- 1. Créer l'utilisateur
CREATE USER myapp_user WITH PASSWORD 'secure_password_123';

-- 2. Créer la base de données
CREATE DATABASE myapp_db OWNER myapp_user;

-- 3. Se connecter à la DB
\c myapp_db

-- 4. Donner les permissions sur le schéma public
GRANT ALL ON SCHEMA public TO myapp_user;
GRANT CREATE ON SCHEMA public TO myapp_user;

-- 5. Permissions sur les tables (existantes et futures)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO myapp_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO myapp_user;

-- Permissions sur les FUTURES tables (important !)
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT ALL ON TABLES TO myapp_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT ALL ON SEQUENCES TO myapp_user;
```

### 🎯 Rôles vs Utilisateurs

```sql
-- Un RÔLE est un groupe de permissions
CREATE ROLE readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly;

-- Un UTILISATEUR peut hériter d'un rôle
CREATE USER analyst WITH PASSWORD 'pass' IN ROLE readonly;

-- Ajouter un user à un rôle existant
GRANT readonly TO another_user;
```

---

## 2. Permissions et Privilèges

### 🔑 Types de Privilèges

| Privilège | Description | Commande |
|-----------|-------------|----------|
| **SELECT** | Lire les données | `GRANT SELECT ON table TO user` |
| **INSERT** | Insérer des données | `GRANT INSERT ON table TO user` |
| **UPDATE** | Modifier des données | `GRANT UPDATE ON table TO user` |
| **DELETE** | Supprimer des données | `GRANT DELETE ON table TO user` |
| **TRUNCATE** | Vider une table | `GRANT TRUNCATE ON table TO user` |
| **REFERENCES** | Créer clés étrangères | `GRANT REFERENCES ON table TO user` |
| **TRIGGER** | Créer des triggers | `GRANT TRIGGER ON table TO user` |
| **CREATE** | Créer objets | `GRANT CREATE ON SCHEMA TO user` |
| **CONNECT** | Se connecter à la DB | `GRANT CONNECT ON DATABASE TO user` |

### 📋 Hiérarchie des Permissions

```
DATABASE
  ├─ CONNECT (connexion à la DB)
  └─ SCHEMA
      ├─ USAGE (utiliser le schéma)
      ├─ CREATE (créer objets)
      └─ TABLES
          ├─ SELECT, INSERT, UPDATE, DELETE
          └─ SEQUENCES
              └─ USAGE, SELECT, UPDATE
```

### ✅ Pattern Complet pour une Application

```sql
-- Utilisateur app avec permissions CRUD
CREATE USER app_user WITH PASSWORD 'pass';

-- 1. Connexion à la database
GRANT CONNECT ON DATABASE mydb TO app_user;

-- 2. Usage du schéma
GRANT USAGE ON SCHEMA public TO app_user;

-- 3. CRUD sur les tables
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;

-- 4. Utilisation des séquences (auto-increment)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- 5. Permissions futures (important !)
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
```

### 🔍 Vérifier les Permissions

```sql
-- Voir les permissions d'un user
\du user_name

-- Permissions sur une table
\dp table_name

-- Permissions sur une database
\l+ database_name

-- Query SQL pour voir les permissions
SELECT grantee, privilege_type 
FROM information_schema.role_table_grants 
WHERE table_name='movies';
```

---

## 3. Index et Optimisation

### 🚀 Pourquoi les Index ?

**Sans index** : Scan complet de la table (O(n))  
**Avec index** : Recherche rapide (O(log n))

```sql
-- Sans index : 500ms pour 1M lignes
SELECT * FROM movies WHERE title = 'Inception';

-- Avec index : 5ms pour 1M lignes
CREATE INDEX idx_movies_title ON movies(title);
SELECT * FROM movies WHERE title = 'Inception';
```

### 📊 Types d'Index

#### **1. B-tree Index (par défaut)**
```sql
CREATE INDEX idx_name ON table(column);
```
- Usage : Égalité, comparaisons (<, >, <=, >=), BETWEEN, ORDER BY
- 95% des cas

#### **2. Hash Index**
```sql
CREATE INDEX idx_hash ON table USING HASH (column);
```
- Usage : Égalité stricte uniquement (=)
- Plus rapide que B-tree pour l'égalité
- Pas de range queries

#### **3. GIN Index (Generalized Inverted)**
```sql
CREATE INDEX idx_json ON table USING GIN (json_column);
```
- Usage : JSONB, arrays, full-text search
- Recherche dans des structures complexes

#### **4. GiST Index (Geometric)**
```sql
CREATE INDEX idx_location ON places USING GIST (location);
```
- Usage : Données géométriques, full-text search

### 🎯 Quand Créer un Index ?

**Créer un index sur** :
- ✅ Colonnes utilisées dans `WHERE`
- ✅ Colonnes utilisées dans `JOIN`
- ✅ Colonnes utilisées dans `ORDER BY`
- ✅ Clés étrangères
- ✅ Colonnes souvent recherchées

**NE PAS indexer** :
- ❌ Petites tables (<1000 lignes)
- ❌ Colonnes rarement utilisées
- ❌ Colonnes modifiées fréquemment
- ❌ Colonnes avec peu de valeurs distinctes (genre: M/F)

### 📈 Index Composites

```sql
-- Index sur plusieurs colonnes
CREATE INDEX idx_user_date ON orders(user_id, created_at);

-- ✅ Utilise l'index
SELECT * FROM orders WHERE user_id = 123 AND created_at > '2024-01-01';
SELECT * FROM orders WHERE user_id = 123;

-- ❌ N'utilise PAS l'index (user_id absent)
SELECT * FROM orders WHERE created_at > '2024-01-01';
```

**Règle** : L'ordre des colonnes compte ! Mettre les colonnes les plus sélectives en premier.

### 🔍 Analyser les Performances

```sql
-- EXPLAIN : Voir le plan d'exécution
EXPLAIN SELECT * FROM movies WHERE title = 'Inception';

-- EXPLAIN ANALYZE : Exécuter et mesurer
EXPLAIN ANALYZE SELECT * FROM movies WHERE title = 'Inception';

-- Résultat :
-- Seq Scan on movies  (cost=0.00..1234.56 rows=1 width=100) (actual time=500.123..500.123)
--   ↑ Mauvais : Scan séquentiel
-- Index Scan using idx_movies_title  (cost=0.42..8.44 rows=1) (actual time=0.123..0.123)
--   ↑ Bon : Utilise l'index
```

### 🧹 Maintenance des Index

```sql
-- Re-indexer (après beaucoup d'INSERT/UPDATE/DELETE)
REINDEX INDEX idx_movies_title;
REINDEX TABLE movies;

-- Mettre à jour les statistiques (pour l'optimiseur)
ANALYZE movies;
VACUUM ANALYZE movies;

-- Voir les index inutilisés
SELECT schemaname, tablename, indexname
FROM pg_stat_user_indexes
WHERE idx_scan = 0;
```

---

## 4. Schémas et Organisation

### 📁 Qu'est-ce qu'un Schéma ?

Un schéma = un **namespace** pour organiser les tables.

```sql
-- Schéma par défaut : public
CREATE TABLE movies (...);  -- Crée public.movies

-- Créer un schéma personnalisé
CREATE SCHEMA inventory;
CREATE TABLE inventory.movies (...);  -- Sépare du public

CREATE SCHEMA billing;
CREATE TABLE billing.orders (...);
```

### 🎯 Cas d'Usage

**1. Multi-tenancy** :
```sql
CREATE SCHEMA tenant_company_a;
CREATE SCHEMA tenant_company_b;
-- Chaque client a ses propres tables
```

**2. Environnements** :
```sql
CREATE SCHEMA dev;
CREATE SCHEMA staging;
CREATE SCHEMA prod;
```

**3. Permissions** :
```sql
CREATE SCHEMA analytics;
GRANT USAGE ON SCHEMA analytics TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO readonly_user;
```

---

## 5. Transactions et ACID

### 💎 Propriétés ACID

| Propriété | Description | Garantie |
|-----------|-------------|----------|
| **Atomicity** | Tout ou rien | Transaction complète ou annulée |
| **Consistency** | Cohérence | Respect des contraintes |
| **Isolation** | Isolement | Transactions indépendantes |
| **Durability** | Durabilité | Données persistées |

### 🔄 Utilisation des Transactions

```sql
-- Transaction simple
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;  -- Valider

-- En cas d'erreur
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
-- Erreur !
ROLLBACK;  -- Annuler tout
```

### 🛡️ Niveaux d'Isolation

```sql
-- Read Uncommitted (non supporté par PostgreSQL)
-- Read Committed (par défaut)
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;

-- Repeatable Read
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;

-- Serializable (le plus strict)
BEGIN TRANSACTION ISOLATION LEVEL SERIALIZABLE;
```

| Niveau | Dirty Read | Non-Repeatable Read | Phantom Read |
|--------|-----------|---------------------|--------------|
| Read Committed | ❌ | ✅ | ✅ |
| Repeatable Read | ❌ | ❌ | ✅ |
| Serializable | ❌ | ❌ | ❌ |

---

## 6. Connexions et Pools

### 🔌 Problème des Connexions

```python
# ❌ MAUVAIS : Nouvelle connexion à chaque requête
def get_movie(id):
    conn = psycopg2.connect(...)  # Coûteux !
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM movies WHERE id = %s", (id,))
    conn.close()
```

**Problème** : Ouvrir une connexion prend 10-50ms. Pour 1000 req/s = crash !

### 🏊 Connection Pool

```python
# ✅ BON : Réutiliser les connexions
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://user:pass@host/db',
    poolclass=QueuePool,
    pool_size=10,        # 10 connexions réutilisables
    max_overflow=20,     # +20 si pic de trafic
    pool_pre_ping=True   # Vérifier si connexion vivante
)
```

### ⚙️ Configuration PostgreSQL

```sql
-- Voir les connexions actuelles
SELECT count(*) FROM pg_stat_activity;

-- Voir la limite
SHOW max_connections;  -- Défaut : 100

-- Modifier (dans postgresql.conf ou Docker)
max_connections = 200
```

**Règle** : Pool size = (nb_workers × nb_services) + buffer  
Exemple : 4 workers × 3 services + 20 buffer = 32 connexions

---

## 7. Performances et Monitoring

### 📊 Requêtes Lentes

```sql
-- Activer le logging des requêtes lentes
log_min_duration_statement = 1000  -- Log si > 1 seconde

-- Voir les requêtes les plus lentes
SELECT query, mean_exec_time, calls 
FROM pg_stat_statements 
ORDER BY mean_exec_time DESC 
LIMIT 10;
```

### 🔍 Identifier les Problèmes

```sql
-- Tables les plus volumineuses
SELECT 
    schemaname, 
    tablename, 
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Index inutilisés (à supprimer)
SELECT 
    schemaname, 
    tablename, 
    indexname, 
    idx_scan 
FROM pg_stat_user_indexes 
WHERE idx_scan = 0;

-- Connexions actives
SELECT pid, usename, application_name, state, query 
FROM pg_stat_activity 
WHERE state = 'active';
```

### ⚡ Optimisations Courantes

```sql
-- 1. VACUUM régulier (nettoie les dead tuples)
VACUUM ANALYZE;

-- 2. Mettre à jour les statistiques
ANALYZE;

-- 3. Augmenter les buffers (postgresql.conf)
shared_buffers = 256MB
work_mem = 16MB
maintenance_work_mem = 128MB

-- 4. Désactiver les logs inutiles en prod
log_statement = 'none'  -- Ou 'ddl' uniquement
```

---

## 8. Sauvegardes et Restauration

### 💾 Types de Sauvegardes

#### **1. Dump Logique (pg_dump)**
```bash
# Sauvegarder une database
pg_dump -U user -h host -d mydb > backup.sql

# Sauvegarder avec compression
pg_dump -U user -d mydb -F c -f backup.dump

# Restaurer
psql -U user -d mydb < backup.sql
pg_restore -U user -d mydb backup.dump
```

#### **2. Backup Physique (pg_basebackup)**
```bash
# Backup complet du cluster
pg_basebackup -U user -D /backup/dir -F tar -z -P

# Point-in-Time Recovery (PITR)
# Permet de restaurer à n'importe quel moment
```

### 📅 Stratégie de Backup

```bash
# Quotidien : dump complet
0 2 * * * pg_dump -U user mydb | gzip > /backups/mydb_$(date +\%Y\%m\%d).sql.gz

# Rétention : garder 7 jours
find /backups -name "*.sql.gz" -mtime +7 -delete
```

### 🔄 Avec Docker Volume

```yaml
# Dans docker-compose.yml
volumes:
  - postgres-data:/var/lib/postgresql/data

# Backup manuel
docker exec postgres_container pg_dump -U user mydb > backup.sql

# Restaurer
docker exec -i postgres_container psql -U user mydb < backup.sql
```

---

## 9. Sécurité

### 🔐 Bonnes Pratiques

**1. Mots de passe forts** :
```sql
-- ❌ JAMAIS de mot de passe faible
CREATE USER app WITH PASSWORD 'password';

-- ✅ Mot de passe fort (généré aléatoirement)
CREATE USER app WITH PASSWORD 'Xk9#mP$vL2@qR8nF';
```

**2. SSL/TLS** :
```python
# Forcer SSL
conn = psycopg2.connect(
    host='db.example.com',
    sslmode='require'  # ou 'verify-full'
)
```

**3. Connexions limitées** :
```sql
-- postgresql.conf
listen_addresses = 'localhost'  -- Ou IP privée uniquement

-- pg_hba.conf : Qui peut se connecter
host    mydb    app_user    172.18.0.0/16    md5
```

**4. Chiffrement** :
```sql
-- Extension pgcrypto
CREATE EXTENSION pgcrypto;

-- Stocker des données chiffrées
INSERT INTO users (email, password) 
VALUES ('user@example.com', crypt('password', gen_salt('bf')));

-- Vérifier
SELECT * FROM users WHERE password = crypt('input', password);
```

### 🛡️ Audit

```sql
-- Activer les logs de connexion
log_connections = on
log_disconnections = on

-- Logger toutes les commandes DDL
log_statement = 'ddl'

-- Voir les logs
SELECT * FROM pg_stat_activity;
```

---

## 10. Migrations

### 🔄 Outils de Migration

**Python : Alembic / Flask-Migrate**
```bash
# Initialiser
flask db init

# Créer une migration
flask db migrate -m "Add movies table"

# Appliquer
flask db upgrade

# Rollback
flask db downgrade
```

### ✅ Bonnes Pratiques de Migration

```python
# ✅ BON : Migration réversible
def upgrade():
    op.add_column('movies', sa.Column('rating', sa.Float))

def downgrade():
    op.drop_column('movies', 'rating')

# ❌ MAUVAIS : Perte de données
def upgrade():
    op.drop_column('movies', 'description')  # Données perdues !
```

### 🎯 Migrations en Production

```sql
-- 1. Toujours tester en staging d'abord
-- 2. Faire un backup avant migration
pg_dump mydb > backup_before_migration.sql

-- 3. Migration progressive
-- Étape 1 : Ajouter colonne (nullable)
ALTER TABLE movies ADD COLUMN rating FLOAT NULL;

-- Étape 2 : Peupler les données
UPDATE movies SET rating = 5.0 WHERE ...;

-- Étape 3 : Rendre obligatoire
ALTER TABLE movies ALTER COLUMN rating SET NOT NULL;

-- 4. Vérifier après migration
SELECT COUNT(*) FROM movies WHERE rating IS NULL;
```

---

## 📝 Checklist de Production

- [ ] Utilisateurs dédiés par service (pas de superuser)
- [ ] Permissions minimales (principe de moindre privilège)
- [ ] Index sur colonnes fréquemment recherchées
- [ ] Connection pool configuré
- [ ] Backups automatiques quotidiens
- [ ] Monitoring des requêtes lentes
- [ ] SSL/TLS activé
- [ ] VACUUM régulier
- [ ] Logs de connexion activés
- [ ] Mots de passe forts
- [ ] Tests de restauration réguliers
- [ ] Documentation des schémas
- [ ] Plan de migration testé

---

## 🔗 Ressources

- [PostgreSQL Official Docs](https://www.postgresql.org/docs/)
- [PostgreSQL Wiki](https://wiki.postgresql.org/)
- [Use The Index, Luke](https://use-the-index-luke.com/) - Guide sur les index
- [Explain.depesz.com](https://explain.depesz.com/) - Analyser EXPLAIN
