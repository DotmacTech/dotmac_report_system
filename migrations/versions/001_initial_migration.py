"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2025-06-25 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Create conversations table
    op.create_table('conversations',
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('contact_name', sa.String(length=255), nullable=True),
        sa.Column('contact_phone', sa.String(length=20), nullable=True),
        sa.Column('assignee_id', sa.Integer(), nullable=True),
        sa.Column('assignee_name', sa.String(length=255), nullable=True),
        sa.Column('team_id', sa.Integer(), nullable=True),
        sa.Column('team_name', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('opened_at', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('first_reply_created_at', sa.DateTime(), nullable=True),
        sa.Column('channel', sa.String(length=50), nullable=True),
        sa.Column('first_response_time', sa.Integer(), nullable=True),
        sa.Column('resolution_time', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('conversation_id')
    )
    
    # Create indexes
    op.create_index('idx_assignee_status', 'conversations', ['assignee_id', 'status'])
    op.create_index('idx_status_created', 'conversations', ['status', 'created_at'])
    op.create_index('idx_team_status', 'conversations', ['team_id', 'status'])
    
    # Create conversation_events table
    op.create_table('conversation_events',
        sa.Column('event_id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=True),
        sa.Column('previous_status', sa.String(length=50), nullable=True),
        sa.Column('new_status', sa.String(length=50), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.Column('assignee_id', sa.Integer(), nullable=True),
        sa.Column('assignee_name', sa.String(length=255), nullable=True),
        sa.Column('raw_webhook_payload', sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.conversation_id'], ),
        sa.PrimaryKeyConstraint('event_id')
    )
    
    op.create_index('idx_conversation_timestamp', 'conversation_events', ['conversation_id', 'timestamp'])
    
    # Create agent_statistics table
    op.create_table('agent_statistics',
        sa.Column('agent_id', sa.Integer(), nullable=False),
        sa.Column('agent_name', sa.String(length=255), nullable=True),
        sa.Column('total_resolved_conversations', sa.Integer(), nullable=True),
        sa.Column('total_active_conversations', sa.Integer(), nullable=True),
        sa.Column('avg_first_response_time', sa.Integer(), nullable=True),
        sa.Column('avg_resolution_time', sa.Integer(), nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('agent_id')
    )

def downgrade():
    op.drop_table('agent_statistics')
    op.drop_index('idx_conversation_timestamp', table_name='conversation_events')
    op.drop_table('conversation_events')
    op.drop_index('idx_team_status', table_name='conversations')
    op.drop_index('idx_status_created', table_name='conversations')
    op.drop_index('idx_assignee_status', table_name='conversations')
    op.drop_table('conversations')
