import pytest
import json
from datetime import datetime
from app import create_app, db
from app.models import Conversation, ConversationEvent, AgentStatistics

@pytest.fixture
def app():
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_webhook_open_status(client):
    """Test webhook processing for open status"""
    payload = {
        "conversation_id": 12280,
        "contact_name": "ADEYEMO TAIWO",
        "contact_phone": "+2348055227109",
        "assignee_id": 49,
        "assignee_name": "Joel Chukwu",
        "team_id": 3,
        "team_name": "technical support",
        "status": "open",
        "timestamp": 1750840523
    }
    
    response = client.post('/webhook/conversation-status/',
                          data=json.dumps(payload),
                          content_type='application/json')
    
    assert response.status_code == 200
    assert response.json['status'] == 'success'
    
    # Check database
    conversation = Conversation.query.filter_by(conversation_id=12280).first()
    assert conversation is not None
    assert conversation.status == 'open'
    assert conversation.assignee_name == 'Joel Chukwu'

def test_webhook_resolved_status(client):
    """Test webhook processing for resolved status"""
    # First create an open conversation
    open_payload = {
        "conversation_id": 12281,
        "contact_name": "Test User",
        "contact_phone": "+1234567890",
        "assignee_id": 50,
        "assignee_name": "Test Agent",
        "team_id": 1,
        "team_name": "support",
        "status": "open",
        "timestamp": 1750840523
    }
    
    client.post('/webhook/conversation-status/',
                data=json.dumps(open_payload),
                content_type='application/json')
    
    # Now resolve it
    resolved_payload = {
        "conversation_id": 12281,
        "assignee_id": 50,
        "assignee_name": "Test Agent",
        "status": "resolved",
        "timestamp": 1750841523,
        "first_reply_created_at": "2025-06-25T08:35:21.950Z"
    }
    
    response = client.post('/webhook/conversation-status/',
                          data=json.dumps(resolved_payload),
                          content_type='application/json')
    
    assert response.status_code == 200
    
    # Check database
    conversation = Conversation.query.filter_by(conversation_id=12281).first()
    assert conversation.status == 'resolved'
    assert conversation.resolution_time is not None

def test_webhook_invalid_payload(client):
    """Test webhook with invalid payload"""
    payload = {
        "invalid_field": "value"
    }
    
    response = client.post('/webhook/conversation-status/',
                          data=json.dumps(payload),
                          content_type='application/json')
    
    assert response.status_code == 500