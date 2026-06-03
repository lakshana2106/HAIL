"""risk intelligence tables

Revision ID: 0007_risk_intelligence_tables
Revises: 0006_trend_intelligence
Create Date: 2026-06-02
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = '0007_risk_intelligence_tables'
down_revision = '0006_trend_intelligence'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'risk_signals',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('source_type', sa.String(length=64), nullable=False),
        sa.Column('source_id', sa.String(length=256), nullable=True),
        sa.Column('signal_text', sa.Text(), nullable=False),
        sa.Column('signal_weight', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )

    op.create_index('ix_risk_signal_source_type', 'risk_signals', ['source_type'])
    op.create_index('ix_risk_signal_source_id', 'risk_signals', ['source_id'])
    op.create_index('ix_risk_signal_created_at', 'risk_signals', ['created_at'])

    # risk_alerts already exists in initial migration; keep backward compatible.


def downgrade():
    op.drop_index('ix_risk_signal_created_at', table_name='risk_signals')
    op.drop_index('ix_risk_signal_source_id', table_name='risk_signals')
    op.drop_index('ix_risk_signal_source_type', table_name='risk_signals')
    op.drop_table('risk_signals')

