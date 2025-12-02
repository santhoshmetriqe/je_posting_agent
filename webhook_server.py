from flask import Flask, request, jsonify
import logging
from database import DatabaseManager
from rabbitmq_client import RabbitMQClient

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize components
db_manager = DatabaseManager()
rabbitmq_client = RabbitMQClient()

@app.route('/pad-completion', methods=['POST'])
def pad_completion_webhook():
    """Webhook to receive PAD flow completion status"""
    try:
        data = request.json
        entry_id = data.get('entry_id')
        status = data.get('status')  # 'success' or 'failed'
        error_message = data.get('error_message', '')
        
        # Map PAD status to our status
        final_status = 'approved' if status == 'success' else 'failed'
        
        # Update database
        with db_manager.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE journal_entries SET status = %s, updated_at = NOW() WHERE id = %s",
                    (final_status, entry_id)
                )
                conn.commit()
        
        # Send to RabbitMQ
        rabbitmq_client.send_status_update(entry_id, final_status)
        
        logging.info(f"PAD completion: {entry_id} -> {final_status}")
        return jsonify({"message": "Status updated"}), 200
        
    except Exception as e:
        logging.error(f"Webhook failed: {e}")
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)