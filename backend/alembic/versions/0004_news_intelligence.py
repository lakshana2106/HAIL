"""news intelligence tables

Revision ID: 0004_news_intelligence
Revises: 0003_competitor_intelligence
Create Date: 2026-06-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = '0004_news_intelligence'
down_revision = '0003_competitor_intelligence'
branch_labels = None
depends_on = None


def upgrade():
    # Extend existing news_articles table
    with op.batch_alter_table('news_articles') as batch_op:
        batch_op.add_column(sa.Column('url', sa.String(2048), nullable=True))
        batch_op.add_column(sa.Column('content_hash', sa.String(64), nullable=True))
        batch_op.add_column(sa.Column('published_date', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('category', sa.String(128), nullable=True))
        batch_op.add_column(sa.Column('sentiment', sa.String(32), nullable=True))
        batch_op.add_column(sa.Column('impact_score', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()))
        # Rename published_at → published_date (already added above; drop old if exists)

    op.create_index('ix_news_url', 'news_articles', ['url'], unique=True)
    op.create_index('ix_news_published', 'news_articles', ['published_date'])
    op.create_index('ix_news_category', 'news_articles', ['category'])

    op.create_table(
        'news_entities',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('article_id', UUID(as_uuid=True), sa.ForeignKey('news_articles.id', ondelete='CASCADE'), nullable=False),
        sa.Column('entity_name', sa.String(256), nullable=False),
        sa.Column('entity_type', sa.String(64), nullable=False),
    )
    op.create_index('ix_entity_article', 'news_entities', ['article_id'])
    op.create_index('ix_entity_name', 'news_entities', ['entity_name'])

    op.create_table(
        'news_events',
        sa.Column('id', UUID(as_uuid=True), primary_key=True),
        sa.Column('article_id', UUID(as_uuid=True), sa.ForeignKey('news_articles.id', ondelete='CASCADE'), nullable=False),
        sa.Column('event_type', sa.String(128), nullable=False),
        sa.Column('title', sa.String(1024), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('impact_level', sa.String(32), nullable=True),
        sa.Column('detected_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
    )
    op.create_index('ix_news_event_detected', 'news_events', ['detected_at'])
    op.create_index('ix_news_event_type', 'news_events', ['event_type'])


def downgrade():
    op.drop_index('ix_news_event_type', 'news_events')
    op.drop_index('ix_news_event_detected', 'news_events')
    op.drop_table('news_events')
    op.drop_index('ix_entity_name', 'news_entities')
    op.drop_index('ix_entity_article', 'news_entities')
    op.drop_table('news_entities')
    op.drop_index('ix_news_category', 'news_articles')
    op.drop_index('ix_news_published', 'news_articles')
    op.drop_index('ix_news_url', 'news_articles')
    with op.batch_alter_table('news_articles') as batch_op:
        batch_op.drop_column('created_at')
        batch_op.drop_column('impact_score')
        batch_op.drop_column('sentiment')
        batch_op.drop_column('category')
        batch_op.drop_column('published_date')
        batch_op.drop_column('content_hash')
        batch_op.drop_column('url')
