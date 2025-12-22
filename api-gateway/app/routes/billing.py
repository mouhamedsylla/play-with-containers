from flask import Blueprint, request, jsonify, current_app
from app.services.rabbitmq_service import RabbitMQService

billing_bp = Blueprint('billing', __name__)

# Instance globale du service RabbitMQ
rabbitmq_service = None

@billing_bp.before_app_request
def init_rabbitmq():
    """Initialiser RabbitMQ au premier appel"""
    global rabbitmq_service
    if rabbitmq_service is None:
        try:
            rabbitmq_service = RabbitMQService()
            rabbitmq_service.connect()
            current_app.logger.info('✅ RabbitMQ service initialized')
        except Exception as e:
            current_app.logger.error(f'❌ Failed to initialize RabbitMQ: {str(e)}')

@billing_bp.route('', methods=['POST'])
def create_billing_order():
    """
    Publication asynchrone vers RabbitMQ.
    Note: Ici on ne peut PAS faire de proxy générique car billing-app 
    est un consumer RabbitMQ, pas une API HTTP. Cette route reste spécifique.
    """
    try:
        data = request.get_json()
        
        # Validation
        required_fields = ['user_id', 'number_of_items', 'total_amount']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': 'Bad Request',
                'message': f'Missing required fields: {", ".join(missing_fields)}',
                'received': data
            }), 400
        
        user_id = data.get('user_id')
        number_of_items = data.get('number_of_items')
        total_amount = data.get('total_amount')
        
        # Validation des types
        if not isinstance(number_of_items, (int, float)) or number_of_items <= 0:
            return jsonify({
                'error': 'Bad Request',
                'message': 'number_of_items must be a positive number'
            }), 400
        
        if not isinstance(total_amount, (int, float)) or total_amount <= 0:
            return jsonify({
                'error': 'Bad Request',
                'message': 'total_amount must be a positive number'
            }), 400
        
        # Vérifier que RabbitMQ est connecté
        if rabbitmq_service is None:
            return jsonify({
                'error': 'Service Unavailable',
                'message': 'RabbitMQ service not available'
            }), 503
        
        current_app.logger.info(f'📦 Publishing billing order: user_id={user_id}, items={number_of_items}, amount={total_amount}')
        
        # Envoyer à RabbitMQ (asynchrone)
        order_data = {
            'user_id': str(user_id),
            'number_of_items': int(number_of_items),
            'total_amount': float(total_amount)
        }
        
        rabbitmq_service.send_billing_order(order_data)
        
        current_app.logger.info('✅ Billing order queued successfully')
        
        # 202 Accepted = requête acceptée mais traitement asynchrone
        return jsonify({
            'message': 'Billing order received and queued for processing',
            'order': order_data,
            'status': 'queued'
        }), 202
        
    except Exception as e:
        current_app.logger.error(f'❌ Error processing billing order: {str(e)}')
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500
