import pytest
from app import create_app, db
from app.models import AgentStatistics, Conversation

@pytest.fixture
def app():
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        
        # Add test data
        agent = AgentStatistics(
            agent_id=1,
            agent_name="Test Agent",
            total_resolved_conversations=10,
            total_active_conversations=2,
            avg_first_response_time=300,
            avg_resolution_time=1800
        )
        db.session.add(agent)
        
        conversation = Conversation(
            conversation_id=1,
            contact_name="Test Contact",
            assignee_id=1,
            assignee_name="Test Agent",
            status="open"
        )
        db.session.add(conversation)
        db.session.commit()
        
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_agents_list(client):
    """Test agents list endpoint"""
    response = client.get('/api/agents/')
    assert response.status_code == 200
    data = response.json
    assert 'agents' in data
    assert len(data['agents']) == 1
    assert data['agents'][0]['agent_name'] == 'Test Agent'

def test_agent_stats(client):
    """Test agent statistics endpoint"""
    response = client.get('/api/agents/1/stats/')
    assert response.status_code == 200
    data = response.json
    assert data['agent_name'] == 'Test Agent'
    assert data['total_resolved_conversations'] == 10

def test_conversations_list(client):
    """Test conversations list endpoint"""
    response = client.get('/api/conversations/')
    assert response.status_code == 200
    data = response.json
    assert 'conversations' in data
    assert len(data['conversations']) == 1

def test_analytics_overview(client):
    """Test analytics overview endpoint"""
    response = client.get('/api/analytics/overview/')
    assert response.status_code == 200
    data = response.json
    assert 'total_conversations' in data
