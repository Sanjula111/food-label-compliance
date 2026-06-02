"""Initial migration - create all tables

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON

revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('email', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('username', sa.String(100), unique=True, nullable=False, index=True),
        sa.Column('full_name', sa.String(255)),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), default='user'),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('company', sa.String(255)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )

    op.create_table(
        'food_labels',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id'), nullable=False),
        sa.Column('filename', sa.String(500), nullable=False),
        sa.Column('original_filename', sa.String(500)),
        sa.Column('file_path', sa.String(1000)),
        sa.Column('file_type', sa.String(20)),
        sa.Column('file_size', sa.Integer),
        sa.Column('status', sa.String(50), default='pending'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )

    op.create_table(
        'ocr_results',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('label_id', sa.Integer, sa.ForeignKey('food_labels.id'), nullable=False),
        sa.Column('raw_text', sa.Text),
        sa.Column('extracted_fields', JSON),
        sa.Column('confidence_score', sa.Float),
        sa.Column('languages_detected', JSON),
        sa.Column('ocr_engine', sa.String(50)),
        sa.Column('processing_time', sa.Float),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'compliance_results',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('label_id', sa.Integer, sa.ForeignKey('food_labels.id'), nullable=False),
        sa.Column('overall_status', sa.String(20)),
        sa.Column('compliance_score', sa.Float),
        sa.Column('checklist_results', JSON),
        sa.Column('missing_fields', JSON),
        sa.Column('warnings', JSON),
        sa.Column('suggestions', JSON),
        sa.Column('ai_analysis', sa.Text),
        sa.Column('report_path', sa.String(1000)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'checklist_rules',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('rule_key', sa.String(100), unique=True, nullable=False),
        sa.Column('rule_name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('category', sa.String(100), default='mandatory'),
        sa.Column('severity', sa.String(20), default='error'),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('regulation_ref', sa.String(255)),
        sa.Column('sort_order', sa.Integer, default=0),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )


def downgrade():
    op.drop_table('checklist_rules')
    op.drop_table('compliance_results')
    op.drop_table('ocr_results')
    op.drop_table('food_labels')
    op.drop_table('users')
