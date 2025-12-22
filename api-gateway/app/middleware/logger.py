import os
import logging
from logging.handlers import RotatingFileHandler
from flask import request, g
import time

def setup_logging(app):
    """Configurer le logging pour l'application"""
    
    # Créer le dossier logs s'il n'existe pas
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    
    # Configuration du logger
    log_file = os.path.join(logs_dir, 'api-gateway.log')
    
    # Handler pour fichier avec rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Handler pour console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    # Ajouter les handlers
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(logging.INFO)
    
    # Middleware pour logger les requêtes
    @app.before_request
    def before_request():
        g.start_time = time.time()
    
    @app.after_request
    def after_request(response):
        if hasattr(g, 'start_time'):
            duration = (time.time() - g.start_time) * 1000  # en ms
            app.logger.info(
                f'{request.method} {request.path} - {response.status_code} - {duration:.2f}ms'
            )
        return response
    
    return app
