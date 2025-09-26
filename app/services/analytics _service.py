from datetime import datetime, timedelta
from sqlalchemy import func, and_
from app import db, cache
from app.models import Conversation, AgentStatistics, ConversationEvent

class AnalyticsService:
    @staticmethod
    @cache.memoize(timeout=300)
    def get_overview_metrics(start_date=None, end_date=None):
        """Get dashboard overview metrics"""
        query = db.session.query(Conversation)
        
        if start_date:
            query = query.filter(Conversation.created_at >= start_date)
        if end_date:
            query = query.filter(Conversation.created_at <= end_date)
        
        total_conversations = query.count()
        active_conversations = query.filter(Conversation.status == 'open').count()
        resolved_conversations = query.filter(Conversation.status == 'resolved').count()
        
        # Average metrics
        avg_response_time = db.session.query(
            func.avg(Conversation.first_response_time)
        ).filter(
            Conversation.first_response_time.isnot(None)
        ).scalar()
        
        avg_resolution_time = db.session.query(
            func.avg(Conversation.resolution_time)
        ).filter(
            Conversation.resolution_time.isnot(None)
        ).scalar()
        
        return {
            'total_conversations': total_conversations,
            'active_conversations': active_conversations,
            'resolved_conversations': resolved_conversations,
            'avg_response_time': int(avg_response_time) if avg_response_time else None,
            'avg_resolution_time': int(avg_resolution_time) if avg_resolution_time else None,
            'resolution_rate': round((resolved_conversations / total_conversations * 100), 2) if total_conversations > 0 else 0
        }
    
    @staticmethod
    def get_trends_data(days=30):
        """Get time-based trends data"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Daily conversation counts
        daily_data = db.session.query(
            func.date(Conversation.created_at).label('date'),
            func.count().label('total'),
            func.sum(func.case([(Conversation.status == 'resolved', 1)], else_=0)).label('resolved')
        ).filter(
            Conversation.created_at >= start_date
        ).group_by(
            func.date(Conversation.created_at)
        ).order_by('date').all()
        
        return [
            {
                'date': row.date.isoformat(),
                'total': row.total,
                'resolved': row.resolved,
                'open': row.total - row.resolved
            }
            for row in daily_data
        ]
    
    @staticmethod
    def get_team_performance():
        """Get team-level statistics"""
        team_stats = db.session.query(
            Conversation.team_name,
            func.count().label('total'),
            func.sum(func.case([(Conversation.status == 'resolved', 1)], else_=0)).label('resolved'),
            func.avg(Conversation.resolution_time).label('avg_resolution_time')
        ).filter(
            Conversation.team_name.isnot(None)
        ).group_by(
            Conversation.team_name
        ).all()
        
        return [
            {
                'team_name': row.team_name,
                'total_conversations': row.total,
                'resolved_conversations': row.resolved,
                'avg_resolution_time': int(row.avg_resolution_time) if row.avg_resolution_time else None,
                'resolution_rate': round((row.resolved / row.total * 100), 2) if row.total > 0 else 0
            }
            for row in team_stats
        ]
