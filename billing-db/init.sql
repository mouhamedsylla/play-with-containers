-- ============================================
-- Billing Database - Auto Initialization  
-- PostgreSQL exécute ce fichier automatiquement au premier démarrage
-- ============================================

-- La database et l'utilisateur sont déjà créés par les variables d'environnement du container
-- POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

-- Permissions (au cas où)
GRANT ALL ON SCHEMA public TO billing_user;
GRANT CREATE ON SCHEMA public TO billing_user;
GRANT USAGE ON SCHEMA public TO billing_user;

-- Créer la table billing_orders (sera aussi créée par Alembic, mais on la définit ici pour référence)
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    number_of_items INTEGER NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(50) DEFAULT 'processed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index
CREATE INDEX IF NOT EXISTS idx_billing_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_billing_created_at ON orders(created_at);

-- Permissions sur la table
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO billing_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO billing_user;

-- Message de confirmation
SELECT 'Billing database initialized!' AS status;
