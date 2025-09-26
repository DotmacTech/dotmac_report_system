from flask_restx import Resource
from flask import Response, request
from datetime import datetime
import csv
import json
import io
from app.models import AgentStatistics, Conversation
from app.services.analytics_service import AnalyticsService

class ExportAgentsCSVResource(Resource):
    def get(self):
        """Export agent statistics as CSV"""
        agents = AgentStatistics.query.all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Agent ID', 'Agent Name', 'Total Resolved', 'Total Active',
            'Avg First Response Time (seconds)', 'Avg Resolution Time (seconds)',
            'Last Updated'
        ])
        
        # Write data
        for agent in agents:
            writer.writerow([
                agent.agent_id,
                agent.agent_name,
                agent.total_resolved_conversations,
                agent.total_active_conversations,
                agent.avg_first_response_time,
                agent.avg_resolution_time,
                agent.last_updated.isoformat() if agent.last_updated else None
            ])
        
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=agents_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'}
        )

class ExportConversationsCSVResource(Resource):
    def get(self):
        """Export conversation data as CSV"""
        # Filter parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        status = request.args.get('status')
        agent_id = request.args.get('agent_id', type=int)
        
        query = Conversation.query
        
        if start_date:
            query = query.filter(Conversation.created_at >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(Conversation.created_at <= datetime.fromisoformat(end_date))
        if status:
            query = query.filter_by(status=status)
        if agent_id:
            query = query.filter_by(assignee_id=agent_id)
        
        conversations = query.order_by(Conversation.created_at.desc()).all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Conversation ID', 'Contact Name', 'Contact Phone', 'Assignee Name',
            'Team Name', 'Status', 'Created At', 'Opened At', 'Resolved At',
            'First Response Time (seconds)', 'Resolution Time (seconds)', 'Channel'
        ])
        
        # Write data
        for conv in conversations:
            writer.writerow([
                conv.conversation_id,
                conv.contact_name,
                conv.contact_phone,
                conv.assignee_name,
                conv.team_name,
                conv.status,
                conv.created_at.isoformat() if conv.created_at else None,
                conv.opened_at.isoformat() if conv.opened_at else None,
                conv.resolved_at.isoformat() if conv.resolved_at else None,
                conv.first_response_time,
                conv.resolution_time,
                conv.channel
            ])
        
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=conversations_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'}
        )

class ExportAnalyticsJSONResource(Resource):
    def get(self):
        """Export complete analytics as JSON"""
        # Get all analytics data
        overview = AnalyticsService.get_overview_metrics()
        trends = AnalyticsService.get_trends_data()
        team_performance = AnalyticsService.get_team_performance()
        
        # Get agent statistics
        agents = AgentStatistics.query.all()
        agent_stats = [agent.to_dict() for agent in agents]
        
        export_data = {
            'export_timestamp': datetime.utcnow().isoformat(),
            'overview_metrics': overview,
            'trends_data': trends,
            'team_performance': team_performance,
            'agent_statistics': agent_stats
        }
        
        return Response(
            json.dumps(export_data, indent=2),
            mimetype='application/json',
            headers={'Content-Disposition': f'attachment; filename=analytics_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'}
        )
