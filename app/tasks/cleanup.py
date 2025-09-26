from datetime import datetime, timedelta
from app import db, scheduler
from app.models import Conversation, ConversationEvent
import logging

logger = logging.getLogger(__name__)

@scheduler.task('cron', id='cleanup_old_data', hour=2, minute=0)
def cleanup_old_data():
    """Clean up old conversation data"""
    try:
        retention_days = 180  # 6 months
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        # Delete old conversation events
        old_events = ConversationEvent.query.filter(
            ConversationEvent.timestamp < cutoff_date
        ).delete()
        
        # Delete old resolved conversations
        old_conversations = Conversation.query.filter(
            Conversation.resolved_at < cutoff_date,
            Conversation.status == 'resolved'
        ).delete()
        
        db.session.commit()
        
        logger.info(f"Cleaned up {old_events} events and {old_conversations} conversations")
        
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")
        db.session.rollback()

@scheduler.task('interval', id='update_agent_stats', minutes=15)
def update_agent_statistics():
    """Update agent statistics periodically"""
    try:
        from app.services.webhook_processor import WebhookProcessor
        
        # Get all unique agent IDs
        agent_ids = db.session.query(Conversation.assignee_id).distinct().all()
        
        for (agent_id,) in agent_ids:
            if agent_id:
                WebhookProcessor._update_agent_statistics(agent_id)
        
        db.session.commit()
        logger.info("Agent statistics updated successfully")
        
    except Exception as e:
        logger.error(f"Error updating agent statistics: {str(e)}")
        db.session.rollback()