import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from app.middleware.logger import setup_logging
from app.routes import proxy_bp, billing_bp, health_bp

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['JSON_SORT_KEYS'] = False
    
    # CORS
    CORS(app)
    
    # Logging
    setup_logging(app)
    
    # Blueprints
    # Proxy générique pour tous les services HTTP
    app.register_blueprint(proxy_bp)
    
    # Routes spécifiques (non-HTTP backends comme RabbitMQ)
    app.register_blueprint(billing_bp, url_prefix='/api/billing')
    app.register_blueprint(health_bp, url_prefix='/health')
    
    # Route principale
    @app.route('/')
    def index():
        from app.routes.proxy import ROUTING_TABLE
        return jsonify({
            'message': 'API Gateway - play-with-containers',
            'version': '2.0.0',
            'architecture': 'Generic Proxy with Routing Table',
            'routes': {
                'http_services': list(ROUTING_TABLE.keys()),
                'async_services': ['/api/billing (RabbitMQ)'],
                'health': '/health'
            },
            'usage': {
                'movies': 'Toutes les routes /api/movies/* sont automatiquement forwardées',
                'billing': 'POST /api/billing publie dans RabbitMQ',
                'new_service': 'Ajoutez simplement une ligne dans ROUTING_TABLE'
            }
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource was not found',
            'timestamp': str(error)
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(error)
        }), 500
    
    print('╔════════════════════════════════════════════╗')
    print('║     API Gateway - Play with Containers    ║')
    print('╚════════════════════════════════════════════╝')
    print(f"📡 Environment: {os.getenv('FLASK_ENV', 'production')}")
    print(f"🎯 Inventory Service: {os.getenv('INVENTORY_SERVICE_URL', 'http://inventory-app:8080')}")
    print(f"🐰 RabbitMQ Host: {os.getenv('RABBITMQ_HOST', 'localhost')}")
    print('═══════════════════════════════════════════════')
    
    return app
