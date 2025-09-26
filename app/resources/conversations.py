from flask_restx import Resource
from flask import request
from datetime import datetime
from app.models import Conversation
from app import db

class ConversationListResource(Resource):
    def get(self):
        """List conversations with filters"""
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        agent_id = request.args.get('agent_id', type=int)
        status = request.args.get('status')
        team_id = request.args.get('team_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = Conversation.query
        
        if agent_id:
            query = query.filter_by(assignee_id=agent_id)
        if status:
            query = query.filter_by(status=status)
        if team_id:
            query = query.filter_by(team_id=team_id)
        if start_date:
            query = query.filter(Conversation.created_at >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(Conversation.created_at <= datetime.fromisoformat(end_date))
        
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

class ConversationDetailResource(Resource):
    def get(self, conversation_id):
        """Get detailed conversation info"""
        conversation = Conversation.query.filter_by(conversation_id=conversation_id).first()
        if not conversation:
            return {'error': 'Conversation not found'}, 404
        
        return conversation.to_dict()

class ActiveConversationsResource(Resource):
    def get(self):
        """Get all active conversations"""
        conversations = Conversation.query.filter_by(status='open').order_by(
            Conversation.created_at.desc()
        ).all()
        
        return {
            'conversations': [conv.to_dict() for conv in conversations],
            'total': len(conversations)
        }

class ResolvedConversationsResource(Resource):
    def get(self):
        """Get resolved conversations"""
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        conversations = Conversation.query.filter_by(status='resolved').order_by(
            Conversation.resolved_at.desc()
        ).paginate(page=page, per_page=limit, error_out=False)
        
        return {
            'conversations': [conv.to_dict() for conv in conversations.items],
            'total': conversations.total,
            'page': page,
            'pages': conversations.pages,
            'has_next': conversations.has_next,
            'has_prev': conversations.has_prev
        }
