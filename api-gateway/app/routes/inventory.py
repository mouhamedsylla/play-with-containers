import os
import requests
from flask import Blueprint, request, current_app

inventory_bp = Blueprint('inventory', __name__)

INVENTORY_SERVICE_URL = os.getenv('INVENTORY_SERVICE_URL', 'http://inventory-app:8080')

@inventory_bp.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
@inventory_bp.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy_to_inventory(path):
    """
    Proxy générique transparent vers inventory-app.
    Forward automatiquement toutes les requêtes sans avoir à redéfinir chaque route.
    """
    try:
        # Construire l'URL cible
        target_url = f"{INVENTORY_SERVICE_URL}/api/movies"
        if path:
            target_url += f"/{path}"
        
        # Logger la requête
        current_app.logger.info(f"📡 PROXY: {request.method} /api/movies/{path} → {target_url}")
        
        # Forward la requête avec tous ses paramètres
        response = requests.request(
            method=request.method,
            url=target_url,
            headers={k: v for k, v in request.headers if k.lower() not in ['host', 'content-length']},
            data=request.get_data(),
            params=request.args,
            allow_redirects=False,
            timeout=10
        )
        
        # Préparer les headers de réponse (exclure certains headers problématiques)
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(k, v) for k, v in response.headers.items() if k.lower() not in excluded_headers]
        
        current_app.logger.info(f"✅ PROXY: {response.status_code} - {len(response.content)} bytes")
        
        return response.content, response.status_code, headers
        
    except requests.exceptions.Timeout:
        current_app.logger.error(f"⏱️ Timeout calling inventory service: {target_url}")
        return {
            'error': 'Gateway Timeout',
            'message': 'Inventory service took too long to respond'
        }, 504
        
    except requests.exceptions.ConnectionError as e:
        current_app.logger.error(f"❌ Connection error to inventory service: {str(e)}")
        return {
            'error': 'Service Unavailable',
            'message': f'Could not reach inventory service: {str(e)}'
        }, 503
        
    except Exception as e:
        current_app.logger.error(f"❌ Unexpected error proxying request: {str(e)}")
        return {
            'error': 'Internal Server Error',
            'message': str(e)
        }, 500
