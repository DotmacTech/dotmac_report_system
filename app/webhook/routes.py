from flask import Blueprint, request, jsonify
from app.services.webhook_processor import WebhookProcessor
import logging

webhook_bp = Blueprint('webhook', __name__, url_prefix='/webhook')
logger = logging.getLogger(__name__)

@webhook_bp.route('/conversation-status/', methods=['POST'])
def conversation_status_webhook():
    """Process conversation status webhook"""
    try:
        payload = request.get_json()
        
        if not payload:
            return jsonify({'error': 'No JSON payload received'}), 400
        
        logger.info(f"Received webhook: {payload}")
        
        success = WebhookProcessor.process_webhook(payload)
        
        if success:
            return jsonify({'status': 'success', 'message': 'Webhook processed'}), 200
        else:
            return jsonify({'status': 'error', 'message': 'Failed to process webhook'}), 500
            
    except Exception as e:
        logger.error(f"Webhook processing error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500