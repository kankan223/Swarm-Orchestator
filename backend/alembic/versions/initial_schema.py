"""Initial schema migration."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = 'initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Create initial database schema."""
    # Events table
    op.create_table(
        'events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('location', sa.String(length=255)),
        sa.Column('status', sa.Enum('ACTIVE', 'COMPLETED', 'CANCELLED', name='eventstatus'), default='ACTIVE'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Venues table
    op.create_table(
        'venues',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('capacity', sa.Integer, nullable=False),
        sa.Column('location', sa.String(length=255)),
        sa.Column('equipment', sa.ARRAY(sa.String), default=[]),
        sa.Column('features', sa.ARRAY(sa.String), default=[]),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Participants table
    op.create_table(
        'participants',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('ATTENDEE', 'SPEAKER', 'VOLUNTEER', 'ORGANIZER', name='participantrole'), nullable=False),
        sa.Column('participant_type', sa.Enum('IN_PERSON', 'HYBRID', 'VIRTUAL', name='participanttype'), default='IN_PERSON'),
        sa.Column('preferences', postgresql.JSONB, default={}),
        sa.Column('availability', postgresql.JSONB, default={}),
        sa.Column('confirmed', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Sessions table
    op.create_table(
        'sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('session_type', sa.Enum('KEYNOTE', 'WORKSHOP', 'TALK', 'PANEL', 'NETWORKING', name='sessiontype'), nullable=False),
        sa.Column('track', sa.String(length=100)),
        sa.Column('duration_minutes', sa.Integer, nullable=False),
        sa.Column('expected_attendance', sa.Integer),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('venues.id')),
        sa.Column('speaker_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('participants.id')),
        sa.Column('meta_data', postgresql.JSONB, default={}),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Approvals table
    op.create_table(
        'approvals',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('agent_id', sa.String(length=100), nullable=False),
        sa.Column('action_type', sa.String(length=100), nullable=False),
        sa.Column('payload', postgresql.JSONB, default={}),
        sa.Column('status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='approvalstatus'), default='PENDING'),
        sa.Column('reviewed_at', sa.DateTime(timezone=True)),
        sa.Column('decision', sa.String(length=20)),
        sa.Column('reason', sa.Text),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Agent logs table
    op.create_table(
        'agent_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('agent_name', sa.String(length=100), nullable=False),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('level', sa.Enum('DEBUG', 'INFO', 'SUCCESS', 'WARNING', 'ERROR', name='loglevel'), default='INFO'),
        sa.Column('message', sa.Text),
        sa.Column('meta_data', postgresql.JSONB, default={}),
        sa.Column('duration_ms', sa.Integer),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    
    # Conflicts table
    op.create_table(
        'conflicts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=sa.text('gen_random_uuid()')),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id'), nullable=False),
        sa.Column('conflict_type', sa.String(length=50), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('resolution', sa.Text),
        sa.Column('status', sa.Enum('PENDING', 'RESOLVED', 'IGNORED', name='conflictstatus'), default='PENDING'),
        sa.Column('meta_data', postgresql.JSONB, default={}),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )


def downgrade():
    """Remove all tables."""
    op.drop_table('conflicts')
    op.drop_table('agent_logs')
    op.drop_table('approvals')
    op.drop_table('sessions')
    op.drop_table('participants')
    op.drop_table('venues')
    op.drop_table('events')
