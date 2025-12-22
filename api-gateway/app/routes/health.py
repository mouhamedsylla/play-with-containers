import os
import time
from flask import Blueprint, jsonify

health_bp = Blueprint('health', __name__)

start_time = time.time()

@health_bp.route('', methods=['GET'])
def health_check():
    """Health check endpoint"""
    uptime = time.time() - start_time
    
    return jsonify({
        'status': 'healthy',
        'uptime_seconds': round(uptime, 2),
        'environment': os.getenv('FLASK_ENV', 'production'),
        'services': {
            'inventory': os.getenv('INVENTORY_SERVICE_URL', 'http://inventory-app:8080'),
            'rabbitmq': os.getenv('RABBITMQ_HOST', 'localhost')
        }
    }), 200
