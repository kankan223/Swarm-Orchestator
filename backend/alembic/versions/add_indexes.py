"""Database indexes migration."""
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision = 'add_indexes'
down_revision = 'initial_schema'
branch_labels = None
depends_on = None


def upgrade():
    """Add performance indexes for all tables."""
    # Participants indexes
    op.create_index(
        'idx_participants_event_email',
        'participants',
        ['event_id', 'email'],
        unique=True
    )
    op.create_index(
        'idx_participants_event_role',
        'participants',
        ['event_id', 'role']
    )
    
    # Sessions indexes
    op.create_index(
        'idx_sessions_event',
        'sessions',
        ['event_id']
    )
    op.create_index(
        'idx_sessions_venue',
        'sessions',
        ['venue_id']
    )
    
    # Venues indexes
    op.create_index(
        'idx_venues_event',
        'venues',
        ['event_id']
    )
    
    # Approvals indexes
    op.create_index(
        'idx_approvals_event_status',
        'approvals',
        ['event_id', 'status']
    )
    op.create_index(
        'idx_approvals_agent_id',
        'approvals',
        ['agent_id']
    )
    
    # Agent logs indexes
    op.create_index(
        'idx_agent_logs_event_agent',
        'agent_logs',
        ['event_id', 'agent_name']
    )
    op.create_index(
        'idx_agent_logs_event_created',
        'agent_logs',
        ['event_id', 'created_at']
    )
    
    # Conflicts indexes
    op.create_index(
        'idx_conflicts_event_status',
        'conflicts',
        ['event_id', 'status']
    )
    op.create_index(
        'idx_conflicts_event_created',
        'conflicts',
        ['event_id', 'created_at']
    )
    
    # GIN indexes for JSONB columns
    op.create_index(
        'idx_participants_preferences',
        'participants',
        ['preferences'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_sessions_meta_data',
        'sessions',
        ['meta_data'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_conflicts_meta_data',
        'conflicts',
        ['meta_data'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_approvals_payload',
        'approvals',
        ['payload'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_agent_logs_meta_data',
        'agent_logs',
        ['meta_data'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_venues_equipment',
        'venues',
        ['equipment'],
        postgresql_using='gin'
    )
    op.create_index(
        'idx_venues_features',
        'venues',
        ['features'],
        postgresql_using='gin'
    )


def downgrade():
    """Remove performance indexes."""
    # Drop indexes
    op.drop_index('idx_participants_event_email', table_name='participants')
    op.drop_index('idx_participants_event_role', table_name='participants')
    op.drop_index('idx_sessions_event', table_name='sessions')
    op.drop_index('idx_sessions_venue', table_name='sessions')
    op.drop_index('idx_venues_event', table_name='venues')
    op.drop_index('idx_approvals_event_status', table_name='approvals')
    op.drop_index('idx_approvals_agent_id', table_name='approvals')
    op.drop_index('idx_agent_logs_event_agent', table_name='agent_logs')
    op.drop_index('idx_agent_logs_event_created', table_name='agent_logs')
    op.drop_index('idx_conflicts_event_status', table_name='conflicts')
    op.drop_index('idx_conflicts_event_created', table_name='conflicts')
    
    # Drop GIN indexes
    op.drop_index('idx_participants_preferences', table_name='participants')
    op.drop_index('idx_sessions_meta_data', table_name='sessions')
    op.drop_index('idx_conflicts_meta_data', table_name='conflicts')
    op.drop_index('idx_approvals_payload', table_name='approvals')
    op.drop_index('idx_agent_logs_meta_data', table_name='agent_logs')
    op.drop_index('idx_venues_equipment', table_name='venues')
    op.drop_index('idx_venues_features', table_name='venues')
