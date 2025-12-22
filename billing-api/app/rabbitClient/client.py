import pika
import os
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.orders import Orders

class Client:
    def __init__(self):
        host = os.environ.get('HOST', 'localhost')
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=host))
        self.channel = self.connection.channel()

        DATABASE_URL = os.environ.get('DB_URL')

        engine = create_engine(DATABASE_URL)
        Session = sessionmaker(bind=engine)
        self.db_session = Session()
        
        # Déclarer la queue
        self.channel.queue_declare(queue='billing_queue', durable=True)

    def process_order(self, order_data):
        """Traite et insère une commande dans la base de données"""
        try:
            # Créer un nouvel objet Order
            new_order = Orders(
                user_id=order_data['user_id'],
                number_of_items=order_data['number_of_items'],
                total_amount=order_data['total_amount']
            )
            
            # Ajouter à la session et committer
            self.db_session.add(new_order)
            self.db_session.commit()
            
            print(f'✅ Order créée: ID={new_order.id}, User={new_order.user_id}, Items={new_order.number_of_items}, Total={new_order.total_amount}')
            return True
            
        except Exception as e:
            print(f'❌ Erreur lors de la création de l\'order: {e}')
            self.db_session.rollback()
            return False

    def run(self):
        def callback(ch, method, properties, body):
            try:
                # Décoder le message JSON
                order_data = json.loads(body.decode('utf-8'))
                print(f'📦 Message reçu: {order_data}')
                
                # Traiter la commande
                if self.process_order(order_data):
                    # Acquitter le message seulement si le traitement réussit
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                else:
                    # Rejeter le message en cas d'erreur
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
                    
            except json.JSONDecodeError as e:
                print(f'❌ Erreur de décodage JSON: {e}')
                print(f'Message brut: {body}')
                # Rejeter les messages malformés
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            except Exception as e:
                print(f'❌ Erreur inattendue: {e}')
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

        # Configuration du consumer
        self.channel.basic_qos(prefetch_count=1)  # Traiter un message à la fois
        self.channel.basic_consume(
            queue='billing_queue', 
            on_message_callback=callback,
            auto_ack=False  # Acquittement manuel pour plus de fiabilité
        )

        print('🚀 [*] En attente de commandes. Pour quitter: CTRL+C')
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            print('\n🛑 Arrêt du consumer...')
            self.channel.stop_consuming()
            self.db_session.close()
            self.connection.close()






