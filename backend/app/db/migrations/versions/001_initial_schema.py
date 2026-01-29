"""Initial database schema

Revision ID: 001
Revises: 
Create Date: 2026-01-29

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True, index=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('is_verified', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )

    # Create sessions table with AI usage tracking
    op.create_table(
        'sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('session_id', sa.String(36), nullable=False, unique=True, index=True),
        sa.Column('token_version', sa.Integer(), default=1, nullable=False),
        sa.Column('device_info', sa.String(255), nullable=True),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('location', sa.String(100), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True, nullable=False),
        sa.Column('revoked', sa.Boolean(), default=False, nullable=False),
        sa.Column('revoked_at', sa.DateTime(), nullable=True),
        sa.Column('revocation_reason', sa.String(100), nullable=True),
        # AI Usage Tracking
        sa.Column('ai_calls_count', sa.Integer(), default=0, nullable=False),
        sa.Column('ai_tokens_used', sa.Integer(), default=0, nullable=False),
        sa.Column('ai_cost_estimate', sa.Float(), default=0.0, nullable=False),
        # Timestamps
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_activity', sa.DateTime(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
    )

    # Create business_profiles table
    op.create_table(
        'business_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('country', sa.String(100), default='India', nullable=False, index=True),
        sa.Column('state', sa.String(100), nullable=True),
        sa.Column('city', sa.String(100), nullable=True),
        sa.Column('business_name', sa.String(255), nullable=True),
        sa.Column('business_idea', sa.Text(), nullable=False),
        sa.Column('business_type', sa.String(100), nullable=False),
        sa.Column('industry', sa.String(100), nullable=False, index=True),
        sa.Column('founders', sa.Integer(), default=1),
        sa.Column('employees', sa.Integer(), default=0),
        sa.Column('budget', sa.Integer(), nullable=True),
        sa.Column('funding_stage', sa.String(50), nullable=True),
        sa.Column('primary_goal', sa.String(50), default='start'),
        sa.Column('timeline', sa.String(100), nullable=True),
        sa.Column('existing_registrations', postgresql.ARRAY(sa.String), default=[]),
        sa.Column('challenges', postgresql.ARRAY(sa.String), default=[]),
        sa.Column('additional_context', postgresql.JSON, default={}),
        # India-specific
        sa.Column('pan_available', sa.Boolean(), nullable=True),
        sa.Column('gst_registered', sa.Boolean(), nullable=True),
        sa.Column('existing_entity_type', sa.String(50), nullable=True),
        # Metadata
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )

    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('business_profile_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('business_profiles.id'), nullable=True),
        sa.Column('title', sa.String(255), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('conversations.id'), nullable=False, index=True),
        sa.Column('role', sa.String(20), nullable=False),  # user, assistant, system, agent
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('agent_id', sa.String(50), nullable=True),
        sa.Column('agent_response', postgresql.JSON, nullable=True),
        sa.Column('orchestration_data', postgresql.JSON, nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('messages')
    op.drop_table('conversations')
    op.drop_table('business_profiles')
    op.drop_table('sessions')
    op.drop_table('users')
