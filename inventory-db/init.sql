-- ============================================
-- Inventory Database - Auto Initialization
-- PostgreSQL exécute ce fichier automatiquement au premier démarrage
-- ============================================

-- La database et l'utilisateur sont déjà créés par les variables d'environnement du container
-- POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

-- Permissions (au cas où)
GRANT ALL ON SCHEMA public TO inventory_user;
GRANT CREATE ON SCHEMA public TO inventory_user;
GRANT USAGE ON SCHEMA public TO inventory_user;

-- Créer la table movies (sera aussi créée par Flask-Migrate, mais on la définit ici pour référence)
CREATE TABLE IF NOT EXISTS movies (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index
CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title);

-- Permissions sur la table
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO inventory_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO inventory_user;

-- Message de confirmation
SELECT 'Inventory database initialized!' AS status;
