"""add regulatory analysis table

Revision ID: 0002_regulatory_analysis
Revises: 0001_initial
Create Date: 2026-06-02
"""
from alembic import op
import sqlalchemy as sa

revision = '0002_regulatory_analysis'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'regulatory_analyses',
        sa.Column('id', sa.UUID(), primary_key=True),
        sa.Column('document_id', sa.String(64)),
        sa.Column('title', sa.String(1024), nullable=False),
        sa.Column('summary', sa.String(4000)),
        sa.Column('impact_analysis', sa.String(8000)),
        sa.Column('affected_areas', sa.JSON()),
        sa.Column('compliance_risks', sa.JSON()),
        sa.Column('recommended_actions', sa.JSON()),
        sa.Column('risk_score', sa.Integer()),
        sa.Column('created_at', sa.DateTime()),
    )


def downgrade():
    op.drop_table('regulatory_analyses')
