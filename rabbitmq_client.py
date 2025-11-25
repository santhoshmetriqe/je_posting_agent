import os
import json
import pika
import logging

class RabbitMQClient:
    def __init__(self):
        self.connection_params = pika.URLParameters(
            os.getenv('RABBITMQ_URL', 'amqp://guest:guest@localhost:5672/')
        )
        self.logger = logging.getLogger(__name__)
    
    def send_status_update(self, entry_id: str, status: str, queue_name: str = 'je_status_updates'):
        """Send status update message to RabbitMQ queue"""
        try:
            connection = pika.BlockingConnection(self.connection_params)
            channel = connection.channel()
            
            # Declare queue
            channel.queue_declare(queue=queue_name, durable=True)
            
            # Prepare message
            from datetime import datetime
            message = {
                'entry_id': entry_id,
                'status': status,
                'timestamp': str(datetime.now()),
                'agent': 'journal_entry'
            }
            
            # Send message
            channel.basic_publish(
                exchange='',
                routing_key=queue_name,
                body=json.dumps(message),
                properties=pika.BasicProperties(delivery_mode=2)  # Make message persistent
            )
            
            connection.close()
            self.logger.info(f"Status update sent for entry {entry_id}: {status}")
            
        except Exception as e:
            self.logger.error(f"Failed to send status update: {e}")