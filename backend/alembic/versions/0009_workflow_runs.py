"""workflow run persistence

Revision ID: 0009_workflow_runs
Revises: 0008_executive_report_intelligence
Create Date: 2026-06-02
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '0009_workflow_runs'
down_revision = '0008_executive_report_intelligence'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'workflow_runs',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('started_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(length=40), nullable=False, server_default='running'),
        sa.Column('execution_log', JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('generated_report_id', UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )

    op.create_index('ix_workflow_runs_started_at', 'workflow_runs', ['started_at'])
    op.create_index('ix_workflow_runs_status', 'workflow_runs', ['status'])


def downgrade():
    op.drop_index('ix_workflow_runs_status', table_name='workflow_runs')
    op.drop_index('ix_workflow_runs_started_at', table_name='workflow_runs')
    op.drop_table('workflow_runs')

