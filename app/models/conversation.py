from datetime import datetime
from app import db

class Conversation(db.Model):
    __tablename__ = 'conversations'
    
    conversation_id = db.Column(db.Integer, primary_key=True)
    contact_name = db.Column(db.String(255))
    contact_phone = db.Column(db.String(20))
    assignee_id = db.Column(db.Integer)
    assignee_name = db.Column(db.String(255))
    team_id = db.Column(db.Integer)
    team_name = db.Column(db.String(255))
    status = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    opened_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    first_reply_created_at = db.Column(db.DateTime)
    channel = db.Column(db.String(50), default='whatsapp')
    
    # Calculated fields
    first_response_time = db.Column(db.Integer)  # seconds
    resolution_time = db.Column(db.Integer)      # seconds
    
    # Indexes for performance
    __table_args__ = (
        db.Index('idx_assignee_status', 'assignee_id', 'status'),
        db.Index('idx_status_created', 'status', 'created_at'),
        db.Index('idx_team_status', 'team_id', 'status'),
    )
    
    def to_dict(self):
        return {
            'conversation_id': self.conversation_id,
            'contact_name': self.contact_name,
            'contact_phone': self.contact_phone,
            'assignee_id': self.assignee_id,
            'assignee_name': self.assignee_name,
            'team_id': self.team_id,
            'team_name': self.team_name,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'opened_at': self.opened_at.isoformat() if self.opened_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'first_reply_created_at': self.first_reply_created_at.isoformat() if self.first_reply_created_at else None,
            'channel': self.channel,
            'first_response_time': self.first_response_time,
            'resolution_time': self.resolution_time
        }