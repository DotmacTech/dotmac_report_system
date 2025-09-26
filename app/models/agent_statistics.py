from datetime import datetime
from app import db

class AgentStatistics(db.Model):
    __tablename__ = 'agent_statistics'
    
    agent_id = db.Column(db.Integer, primary_key=True)
    agent_name = db.Column(db.String(255))
    total_resolved_conversations = db.Column(db.Integer, default=0)
    total_active_conversations = db.Column(db.Integer, default=0)
    avg_first_response_time = db.Column(db.Integer)  # seconds
    avg_resolution_time = db.Column(db.Integer)      # seconds
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        def format_time(seconds):
            if not seconds:
                return None
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            if hours > 0:
                return f"{hours}h {minutes}m"
            return f"{minutes}m {seconds % 60}s"
        
        return {
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            'total_resolved_conversations': self.total_resolved_conversations,
            'total_active_conversations': self.total_active_conversations,
            'avg_first_response_time': self.avg_first_response_time,
            'avg_first_response_time_formatted': format_time(self.avg_first_response_time),
            'avg_resolution_time': self.avg_resolution_time,
            'avg_resolution_time_formatted': format_time(self.avg_resolution_time),
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }