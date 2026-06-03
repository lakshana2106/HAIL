"""competitor intelligence tables

Revision ID: 0003_competitor_intelligence
Revises: 0002_regulatory_analysis
Create Date: 2026-06-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '0003_competitor_intelligence'
down_revision = '0002_regulatory_analysis'
branch_labels = None
depends_on = None


def upgrade():
    # Extend existing competitors table with sector + created_at
    with op.batch_alter_table('competitors') as batch_op:
        batch_op.add_column(sa.Column('sector', sa.String(128), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()))
        # Ensure unique constraint on company_name
        batch_op.create_unique_constraint('uq_competitors_company_name', ['company_name'])

    op.create_table(
        'competitor_products',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('competitor_id', UUID(as_uuid=True), sa.ForeignKey('competitors.id', ondelete='CASCADE'), nullable=False),
        sa.Column('product_name', sa.String(512), nullable=False),
        sa.Column('category', sa.String(256), nullable=True),
        sa.Column('interest_rate', sa.Float(), nullable=True),
        sa.Column('pricing_info', JSONB, nullable=True),
        sa.Column('features', JSONB, nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_comp_product_name', 'competitor_products', ['competitor_id', 'product_name'])

    op.create_table(
        'competitor_events',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('competitor_id', UUID(as_uuid=True), sa.ForeignKey('competitors.id', ondelete='CASCADE'), nullable=False),
        sa.Column('event_type', sa.String(128), nullable=False),
        sa.Column('title', sa.String(1024), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('detected_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_comp_event_detected', 'competitor_events', ['competitor_id', 'detected_at'])


def downgrade():
    op.drop_index('ix_comp_event_detected', 'competitor_events')
    op.drop_table('competitor_events')
    op.drop_index('ix_comp_product_name', 'competitor_products')
    op.drop_table('competitor_products')
    with op.batch_alter_table('competitors') as batch_op:
        batch_op.drop_constraint('uq_competitors_company_name')
        batch_op.drop_column('created_at')
        batch_op.drop_column('sector')
