from flask_restx import Resource
from flask import request, jsonify
from datetime import datetime, timedelta
from app.models import Conversation, AgentStatistics
from app import db
from sqlalchemy import func

class GrafanaMetricsResource(Resource):
    def get(self):
        """Grafana-compatible metrics endpoint"""
        metric_type = request.args.get('type', 'overview')
        
        if metric_type == 'overview':
            return self._get_overview_metrics()
        elif metric_type == 'timeseries':
            return self._get_timeseries_metrics()
        elif metric_type == 'agents':
            return self._get_agent_metrics()
        else:
            return {'error': 'Invalid metric type'}, 400
    
    def _get_overview_metrics(self):
        """Get overview metrics for Grafana"""
        total_conversations = Conversation.query.count()
        active_conversations = Conversation.query.filter_by(status='open').count()
        resolved_conversations = Conversation.query.filter_by(status='resolved').count()
        
        return {
            'total_conversations': total_conversations,
            'active_conversations': active_conversations,
            'resolved_conversations': resolved_conversations,
            'resolution_rate': round((resolved_conversations / total_conversations * 100), 2) if total_conversations > 0 else 0
        }
    
    def _get_timeseries_metrics(self):
        """Get time-series data for Grafana charts"""
        days = request.args.get('days', 7, type=int)
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get daily conversation counts
        daily_data = db.session.query(
            func.date(Conversation.created_at).label('date'),
            func.count().label('total'),
            func.sum(func.case([(Conversation.status == 'resolved', 1)], else_=0)).label('resolved')
        ).filter(
            Conversation.created_at >= start_date
        ).group_by(
            func.date(Conversation.created_at)
        ).order_by('date').all()
        
        return {
            'datapoints': [
                {
                    'time': int(datetime.combine(row.date, datetime.min.time()).timestamp() * 1000),
                    'total': row.total,
                    'resolved': row.resolved,
                    'open': row.total - row.resolved
                }
                for row in daily_data
            ]
        }
    
    def _get_agent_metrics(self):
        """Get agent performance metrics for Grafana"""
        agents = AgentStatistics.query.all()
        return {
            'agents': [
                {
                    'agent_id': agent.agent_id,
                    'agent_name': agent.agent_name,
                    'resolved_count': agent.total_resolved_conversations,
                    'active_count': agent.total_active_conversations,
                    'avg_response_time': agent.avg_first_response_time,
                    'avg_resolution_time': agent.avg_resolution_time
                }
                for agent in agents
            ]
        }