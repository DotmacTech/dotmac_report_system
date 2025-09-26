from flask_restx import Resource, fields
from flask import request
from app.models import AgentStatistics, Conversation
from app import db

class AgentListResource(Resource):
    def get(self):
        """List all agents with basic stats"""
        agents = AgentStatistics.query.all()
        return {
            'agents': [agent.to_dict() for agent in agents],
            'total': len(agents)
        }

class AgentStatsResource(Resource):
    def get(self, agent_id):
        """Get detailed agent statistics"""
        agent = AgentStatistics.query.filter_by(agent_id=agent_id).first()
        if not agent:
            return {'error': 'Agent not found'}, 404
        
        return agent.to_dict()

class AgentConversationsResource(Resource):
    def get(self, agent_id):
        """Get agent's conversation history"""
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        
        query = Conversation.query.filter_by(assignee_id=agent_id)
        
        if status:
            query = query.filter_by(status=status)
        
        conversations = query.order_by(Conversation.created_at.desc()).paginate(
            page=page, per_page=limit, error_out=False
        )
        
        return {
            'conversations': [conv.to_dict() for conv in conversations.items],
            'total': conversations.total,
            'page': page,
            'pages': conversations.pages,
            'has_next': conversations.has_next,
            'has_prev': conversations.has_prev
        }

class AgentLeaderboardResource(Resource):
    def get(self):
        """Get agent performance ranking"""
        agents = AgentStatistics.query.order_by(
            AgentStatistics.total_resolved_conversations.desc()
        ).all()
        
        return {
            'leaderboard': [
                {
                    **agent.to_dict(),
                    'rank': idx + 1
                }
                for idx, agent in enumerate(agents)
            ]
        }