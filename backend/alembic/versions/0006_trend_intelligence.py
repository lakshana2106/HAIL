"""trend intelligence tables

Revision ID: 0006_trend_intelligence
Revises: 0005_sentiment_intelligence
Create Date: 2026-06-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '0006_trend_intelligence'
down_revision = '0005_sentiment_intelligence'
branch_labels = None
depends_on = None


def upgrade():
    # Extend existing market_trends table with new columns
    with op.batch_alter_table('market_trends') as batch_op:
        batch_op.add_column(sa.Column('trend_category',   sa.String(128), nullable=True))
        batch_op.add_column(sa.Column('growth_rate',      sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('confidence_score', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('summary',          sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('opportunities',    JSONB, nullable=True))
        batch_op.add_column(sa.Column('risks',            JSONB, nullable=True))
        batch_op.add_column(sa.Column('recommendations',  JSONB, nullable=True))
        batch_op.add_column(sa.Column('market_impact',    sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('created_at',       sa.DateTime(), nullable=True, server_default=sa.func.now()))
        batch_op.add_column(sa.Column('updated_at',       sa.DateTime(), nullable=True, server_default=sa.func.now()))
        batch_op.create_unique_constraint('uq_trend_name', ['trend_name'])

    op.create_index('ix_trend_score',    'market_trends', ['trend_score'])
    op.create_index('ix_trend_category', 'market_trends', ['trend_category'])
    op.create_index('ix_trend_created',  'market_trends', ['created_at'])

    op.create_table(
        'trend_signals',
        sa.Column('id',            UUID(as_uuid=True), primary_key=True),
        sa.Column('trend_id',      UUID(as_uuid=True), nullable=False),
        sa.Column('source_type',   sa.String(64),  nullable=False),
        sa.Column('source_id',     sa.String(256), nullable=True),
        sa.Column('signal_text',   sa.Text(),      nullable=False),
        sa.Column('signal_weight', sa.Float(),     nullable=True),
        sa.Column('created_at',    sa.DateTime(),  nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_signal_trend',   'trend_signals', ['trend_id'])
    op.create_index('ix_signal_source',  'trend_signals', ['source_type'])
    op.create_index('ix_signal_created', 'trend_signals', ['created_at'])


def downgrade():
    op.drop_index('ix_signal_created', 'trend_signals')
    op.drop_index('ix_signal_source',  'trend_signals')
    op.drop_index('ix_signal_trend',   'trend_signals')
    op.drop_table('trend_signals')
    op.drop_index('ix_trend_created',  'market_trends')
    op.drop_index('ix_trend_category', 'market_trends')
    op.drop_index('ix_trend_score',    'market_trends')
    with op.batch_alter_table('market_trends') as batch_op:
        batch_op.drop_constraint('uq_trend_name')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.drop_column('market_impact')
        batch_op.drop_column('recommendations')
        batch_op.drop_column('risks')
        batch_op.drop_column('opportunities')
        batch_op.drop_column('summary')
        batch_op.drop_column('confidence_score')
        batch_op.drop_column('growth_rate')
        batch_op.drop_column('trend_category')
