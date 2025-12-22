import os
import requests
from flask import Blueprint, request, current_app

proxy_bp = Blueprint('proxy', __name__)

# Table de routage : prefix → service backend
# Pour ajouter un nouveau service, ajoutez simplement une ligne ici
ROUTING_TABLE = {
    # Inventory Service - Gestion des films
    '/api/movies': os.getenv('INVENTORY_SERVICE_URL', 'http://inventory-app:8080') + '/api/movies',
    
    # Billing Service - Note: billing-app est un consumer RabbitMQ, pas une API HTTP
    # Les requêtes billing passent par /api/billing qui publie dans RabbitMQ (voir billing.py)
    
    # Ajoutez d'autres services HTTP ici :
    # '/api/users': os.getenv('USER_SERVICE_URL', 'http://user-app:8080') + '/api/users',
    # '/api/products': os.getenv('PRODUCT_SERVICE_URL', 'http://product-app:8080') + '/api/products',
}

@proxy_bp.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy_request(path):
    """
    Proxy générique unique pour TOUS les services.
    Route automatiquement vers le bon service backend selon le prefix de l'URL.
    """
    
    # Reconstituer le chemin complet de la requête
    full_path = f"/{path}"
    
    # Trouver le service cible dans la table de routage
    target_service = None
    matched_prefix = None
    
    for prefix, backend_url in ROUTING_TABLE.items():
        if full_path.startswith(prefix):
            matched_prefix = prefix
            target_service = backend_url
            break
    
    # Si aucun service ne correspond
    if not target_service:
        current_app.logger.warning(f"⚠️ No route found for: {full_path}")
        return {
            'error': 'Not Found',
            'message': f'No backend service configured for path: {full_path}',
            'available_routes': list(ROUTING_TABLE.keys())
        }, 404
    
    # Construire l'URL cible en enlevant le prefix et en ajoutant le reste du path
    remaining_path = full_path[len(matched_prefix):].lstrip('/')
    target_url = target_service
    if remaining_path:
        target_url += f"/{remaining_path}"
    
    try:
        # Logger la requête
        current_app.logger.info(
            f"📡 PROXY: {request.method} {full_path} → {target_url}"
        )
        
        # Forward la requête
        response = requests.request(
            method=request.method,
            url=target_url,
            headers={k: v for k, v in request.headers if k.lower() not in ['host', 'content-length']},
            data=request.get_data(),
            params=request.args,
            allow_redirects=False,
            timeout=10
        )
        
        # Préparer les headers de réponse
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(k, v) for k, v in response.headers.items() if k.lower() not in excluded_headers]
        
        current_app.logger.info(
            f"✅ PROXY: {response.status_code} - {len(response.content)} bytes"
        )
        
        return response.content, response.status_code, headers
        
    except requests.exceptions.Timeout:
        current_app.logger.error(f"⏱️ Timeout calling {target_url}")
        return {
            'error': 'Gateway Timeout',
            'message': 'Backend service took too long to respond'
        }, 504
        
    except requests.exceptions.ConnectionError as e:
        current_app.logger.error(f"❌ Connection error to {target_url}: {str(e)}")
        return {
            'error': 'Service Unavailable',
            'message': f'Could not reach backend service: {str(e)}'
        }, 503
        
    except Exception as e:
        current_app.logger.error(f"❌ Unexpected error proxying to {target_url}: {str(e)}")
        return {
            'error': 'Internal Server Error',
            'message': str(e)
        }, 500
