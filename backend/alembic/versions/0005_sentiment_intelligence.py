"""sentiment intelligence tables

Revision ID: 0005_sentiment_intelligence
Revises: 0004_news_intelligence
Create Date: 2026-06-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '0005_sentiment_intelligence'
down_revision = '0004_news_intelligence'
branch_labels = None
depends_on = None


def upgrade():
    # Extend existing customer_reviews table
    with op.batch_alter_table('customer_reviews') as batch_op:
        batch_op.add_column(sa.Column('review_hash', sa.String(64), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()))

    op.create_index('ix_review_company', 'customer_reviews', ['company_name'])
    op.create_index('ix_review_source',  'customer_reviews', ['source'])
    op.create_index('ix_review_date',    'customer_reviews', ['review_date'])
    op.create_index('ix_review_hash',    'customer_reviews', ['review_hash'], unique=True)

    op.create_table(
        'review_sentiments',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('review_id', UUID(as_uuid=True), sa.ForeignKey('customer_reviews.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('sentiment', sa.String(32), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('detected_topics', JSONB, nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_sent_review', 'review_sentiments', ['review_id'])
    op.create_index('ix_sent_label',  'review_sentiments', ['sentiment'])

    op.create_table(
        'sentiment_insights',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('company_name', sa.String(256), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('overall_sentiment', sa.String(32), nullable=True),
        sa.Column('positive_themes', JSONB, nullable=True),
        sa.Column('negative_themes', JSONB, nullable=True),
        sa.Column('emerging_issues', JSONB, nullable=True),
        sa.Column('recommendations', JSONB, nullable=True),
        sa.Column('review_count', sa.String(16), nullable=True),
        sa.Column('generated_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_insight_company',   'sentiment_insights', ['company_name'])
    op.create_index('ix_insight_generated', 'sentiment_insights', ['generated_at'])


def downgrade():
    op.drop_index('ix_insight_generated', 'sentiment_insights')
    op.drop_index('ix_insight_company',   'sentiment_insights')
    op.drop_table('sentiment_insights')
    op.drop_index('ix_sent_label',  'review_sentiments')
    op.drop_index('ix_sent_review', 'review_sentiments')
    op.drop_table('review_sentiments')
    op.drop_index('ix_review_hash',    'customer_reviews')
    op.drop_index('ix_review_date',    'customer_reviews')
    op.drop_index('ix_review_source',  'customer_reviews')
    op.drop_index('ix_review_company', 'customer_reviews')
    with op.batch_alter_table('customer_reviews') as batch_op:
        batch_op.drop_column('created_at')
        batch_op.drop_column('review_hash')
