from datetime import datetime
from app import db, socketio
from app.models import Conversation, ConversationEvent, AgentStatistics
import logging

logger = logging.getLogger(__name__)

class WebhookProcessor:
    @staticmethod
    def process_webhook(payload):
        """Process incoming webhook payload"""
        try:
            conversation_id = payload.get('conversation_id')
            status = payload.get('status')
            
            if not conversation_id or not status:
                raise ValueError("Missing required fields: conversation_id or status")
            
            # Get or create conversation
            conversation = Conversation.query.filter_by(
                conversation_id=conversation_id
            ).first()
            
            if status == 'open':
                return WebhookProcessor._process_open_status(conversation, payload)
            elif status == 'resolved':
                return WebhookProcessor._process_resolved_status(conversation, payload)
            else:
                logger.warning(f"Unknown status: {status}")
                return False
                
        except Exception as e:
            logger.error(f"Error processing webhook: {str(e)}")
            db.session.rollback()
            return False
    
    @staticmethod
    def _process_open_status(conversation, payload):
        """Process conversation open status"""
        conversation_id = payload.get('conversation_id')
        timestamp = datetime.fromtimestamp(payload.get('timestamp', 0))
        
        if not conversation:
            # Create new conversation
            conversation = Conversation(
                conversation_id=conversation_id,
                contact_name=payload.get('contact_name'),
                contact_phone=payload.get('contact_phone'),
                assignee_id=payload.get('assignee_id'),
                assignee_name=payload.get('assignee_name'),
                team_id=payload.get('team_id'),
                team_name=payload.get('team_name'),
                status='open',
                opened_at=timestamp,
                created_at=timestamp
            )
            db.session.add(conversation)
        else:
            # Update existing conversation
            conversation.status = 'open'
            conversation.opened_at = timestamp
            conversation.assignee_id = payload.get('assignee_id')
            conversation.assignee_name = payload.get('assignee_name')
            conversation.updated_at = datetime.utcnow()
        
        # Log event
        event = ConversationEvent(
            conversation_id=conversation_id,
            previous_status=conversation.status if conversation else None,
            new_status='open',
            timestamp=timestamp,
            assignee_id=payload.get('assignee_id'),
            assignee_name=payload.get('assignee_name'),
            raw_webhook_payload=payload
        )
        db.session.add(event)
        
        # Update agent statistics
        WebhookProcessor._update_agent_statistics(payload.get('assignee_id'))
        
        db.session.commit()
        
        # Emit real-time update
        socketio.emit('conversation_opened', {
            'conversation_id': conversation_id,
            'assignee_name': payload.get('assignee_name'),
            'contact_name': payload.get('contact_name')
        })
        
        return True
    
    @staticmethod
    def _process_resolved_status(conversation, payload):
        """Process conversation resolved status"""
        if not conversation:
            logger.error(f"Conversation {payload.get('conversation_id')} not found for resolution")
            return False
        
        timestamp = datetime.fromtimestamp(payload.get('timestamp', 0))
        first_reply_str = payload.get('first_reply_created_at')
        
        # Parse first reply timestamp
        first_reply_created_at = None
        if first_reply_str:
            try:
                first_reply_created_at = datetime.fromisoformat(
                    first_reply_str.replace('Z', '+00:00')
                )
            except:
                logger.warning(f"Could not parse first_reply_created_at: {first_reply_str}")
        
        # Update conversation
        conversation.status = 'resolved'
        conversation.resolved_at = timestamp
        conversation.assignee_id = payload.get('assignee_id')
        conversation.assignee_name = payload.get('assignee_name')
        conversation.first_reply_created_at = first_reply_created_at
        conversation.updated_at = datetime.utcnow()
        
        # Calculate response and resolution times
        if conversation.opened_at and first_reply_created_at:
            conversation.first_response_time = int(
                (first_reply_created_at - conversation.opened_at).total_seconds()
            )
        
        if conversation.opened_at:
            conversation.resolution_time = int(
                (timestamp - conversation.opened_at).total_seconds()
            )
        
        # Log event
        event = ConversationEvent(
            conversation_id=conversation.conversation_id,
            previous_status='open',
            new_status='resolved',
            timestamp=timestamp,
            assignee_id=payload.get('assignee_id'),
            assignee_name=payload.get('assignee_name'),
            raw_webhook_payload=payload
        )
        db.session.add(event)
        
        # Update agent statistics
        WebhookProcessor._update_agent_statistics(payload.get('assignee_id'))
        
        db.session.commit()
        
        # Emit real-time update
        socketio.emit('conversation_resolved', {
            'conversation_id': conversation.conversation_id,
            'assignee_name': payload.get('assignee_name'),
            'resolution_time': conversation.resolution_time
        })
        
        return True
    
    @staticmethod
    def _update_agent_statistics(agent_id):
        """Update agent statistics"""
        if not agent_id:
            return
        
        # Get agent stats
        agent_stats = AgentStatistics.query.filter_by(agent_id=agent_id).first()
        
        # Calculate current statistics
        resolved_count = db.session.query(Conversation).filter_by(
            assignee_id=agent_id, status='resolved'
        ).count()
        
        active_count = db.session.query(Conversation).filter_by(
            assignee_id=agent_id, status='open'
        ).count()
        
        # Calculate average response time
        avg_response = db.session.query(
            db.func.avg(Conversation.first_response_time)
        ).filter(
            Conversation.assignee_id == agent_id,
            Conversation.first_response_time.isnot(None)
        ).scalar()
        
        # Calculate average resolution time
        avg_resolution = db.session.query(
            db.func.avg(Conversation.resolution_time)
        ).filter(
            Conversation.assignee_id == agent_id,
            Conversation.resolution_time.isnot(None)
        ).scalar()
        
        # Get agent name
        agent_name = db.session.query(Conversation.assignee_name).filter_by(
            assignee_id=agent_id
        ).first()
        
        if not agent_stats:
            agent_stats = AgentStatistics(
                agent_id=agent_id,
                agent_name=agent_name[0] if agent_name else f"Agent {agent_id}"
            )
            db.session.add(agent_stats)
        
        # Update statistics
        agent_stats.total_resolved_conversations = resolved_count
        agent_stats.total_active_conversations = active_count
        agent_stats.avg_first_response_time = int(avg_response) if avg_response else None
        agent_stats.avg_resolution_time = int(avg_resolution) if avg_resolution else None
        agent_stats.last_updated = datetime.utcnow()
