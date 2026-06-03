"""executive report intelligence tables

Revision ID: 0008_executive_report_intelligence
Revises: 0007_risk_intelligence_tables
Create Date: 2026-06-02
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '0008_executive_report_intelligence'
down_revision = '0007_risk_intelligence_tables'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'executive_reports',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('report_type', sa.String(length=80), nullable=False, server_default='Executive'),
        sa.Column('executive_summary', sa.Text(), nullable=True),
        sa.Column('market_overview', sa.Text(), nullable=True),
        sa.Column('competitor_analysis', sa.Text(), nullable=True),
        sa.Column('sentiment_analysis', sa.Text(), nullable=True),
        sa.Column('regulatory_analysis', sa.Text(), nullable=True),
        sa.Column('trend_analysis', sa.Text(), nullable=True),
        sa.Column('risk_analysis', sa.Text(), nullable=True),
        sa.Column('opportunities', JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('recommendations', JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('generated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )

    op.create_index('ix_executive_reports_generated_at', 'executive_reports', ['generated_at'])
    op.create_index('ix_executive_reports_report_type', 'executive_reports', ['report_type'])


def downgrade():
    op.drop_index('ix_executive_reports_report_type', table_name='executive_reports')
    op.drop_index('ix_executive_reports_generated_at', table_name='executive_reports')
    op.drop_table('executive_reports')

