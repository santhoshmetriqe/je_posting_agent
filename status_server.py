from flask import Flask, request, jsonify
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Store status updates
status_updates = {}

@app.route('/status-update', methods=['POST'])
def receive_status_update():
    """Receive status updates from Power Automate"""
    try:
        data = request.json
        job_id = data.get('job_id')
        status = data.get('status')
        entry_id = data.get('entry_id')
        
        status_updates[job_id] = {
            'status': status,
            'entry_id': entry_id
        }
        
        logging.info(f"Status update received: {job_id} -> {status}")
        return jsonify({"message": "Status received"}), 200
        
    except Exception as e:
        logging.error(f"Status update failed: {e}")
        return jsonify({"error": str(e)}), 400

@app.route('/get-status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get status for a job ID"""
    status_info = status_updates.get(job_id, {"status": "pending"})
    return jsonify(status_info)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)