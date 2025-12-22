import os
import json
import pika

class RabbitMQService:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.queue_name = 'billing_queue'
        
    def connect(self):
        """Se connecter à RabbitMQ"""
        try:
            rabbitmq_host = os.getenv('RABBITMQ_HOST', 'localhost')
            rabbitmq_user = os.getenv('RABBITMQ_USER', 'guest')
            rabbitmq_pass = os.getenv('RABBITMQ_PASSWORD', 'guest')
            
            credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)
            parameters = pika.ConnectionParameters(
                host=rabbitmq_host,
                port=5672,
                credentials=credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            
            print(f'🐰 Connecting to RabbitMQ at {rabbitmq_host}...')
            
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Déclarer la queue avec durabilité
            self.channel.queue_declare(
                queue=self.queue_name,
                durable=True
            )
            
            print(f'✅ Connected to RabbitMQ successfully')
            print(f'📮 Queue "{self.queue_name}" is ready')
            
        except Exception as e:
            print(f'❌ Failed to connect to RabbitMQ: {str(e)}')
            raise
    
    def send_billing_order(self, order_data):
        """Envoyer un ordre de facturation à la queue"""
        try:
            if not self.channel:
                raise Exception('RabbitMQ channel not initialized')
            
            message = json.dumps(order_data)
            
            self.channel.basic_publish(
                exchange='',
                routing_key=self.queue_name,
                body=message,
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Message persistant
                )
            )
            
            print(f'📤 Message sent to RabbitMQ: {order_data}')
            return True
            
        except Exception as e:
            print(f'❌ Error sending message to RabbitMQ: {str(e)}')
            raise
    
    def close(self):
        """Fermer la connexion RabbitMQ"""
        try:
            if self.channel:
                self.channel.close()
                print('✅ RabbitMQ channel closed')
            if self.connection:
                self.connection.close()
                print('✅ RabbitMQ connection closed')
        except Exception as e:
            print(f'❌ Error closing RabbitMQ connection: {str(e)}')
