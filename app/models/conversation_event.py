from datetime import datetime
from app import db

class ConversationEvent(db.Model):
    __tablename__ = 'conversation_events'
    
    event_id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.conversation_id'))
    previous_status = db.Column(db.String(50))
    new_status = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    assignee_id = db.Column(db.Integer)
    assignee_name = db.Column(db.String(255))
    raw_webhook_payload = db.Column(db.JSON)
    
    # Relationship
    conversation = db.relationship('Conversation', backref='events')
    
    # Index for performance
    __table_args__ = (
        db.Index('idx_conversation_timestamp', 'conversation_id', 'timestamp'),
    )
    
    def to_dict(self):
        return {
            'event_id': self.event_id,
            'conversation_id': self.conversation_id,
            'previous_status': self.previous_status,
            'new_status': self.new_status,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'assignee_id': self.assignee_id,
            'assignee_name': self.assignee_name,
            'raw_webhook_payload': self.raw_webhook_payload
        }