"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2026-06-02
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'documents',
        sa.Column('id', sa.UUID(), primary_key=True),
        sa.Column('title', sa.String(512), nullable=False),
        sa.Column('filename', sa.String(512)),
        sa.Column('uploaded_at', sa.DateTime()),
        sa.Column('metadata', sa.JSON()),
    )

    op.create_table(
        'document_chunks',
        sa.Column('id', sa.UUID(), primary_key=True),
        sa.Column('document_id', sa.UUID(), sa.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False),
        sa.Column('chunk_index', sa.Integer(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('qdrant_id', sa.String(128)),
        sa.Column('created_at', sa.DateTime()),
    )

    # other domain tables (simplified)
    op.create_table('competitors', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('company_name', sa.String(256)), sa.Column('website', sa.String(512)), sa.Column('description', sa.Text()))
    op.create_table('news_articles', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('title', sa.String(1024)), sa.Column('content', sa.Text()), sa.Column('source', sa.String(256)), sa.Column('published_at', sa.DateTime()), sa.Column('metadata', sa.JSON()))
    op.create_table('customer_reviews', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('source', sa.String(64)), sa.Column('company_name', sa.String(256)), sa.Column('rating', sa.Float()), sa.Column('review_text', sa.Text()), sa.Column('review_date', sa.DateTime()), sa.Column('metadata', sa.JSON()))
    op.create_table('market_trends', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('trend_name', sa.String(256)), sa.Column('trend_score', sa.Float()), sa.Column('detected_date', sa.DateTime()))
    op.create_table('risk_alerts', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('risk_type', sa.String(256)), sa.Column('severity', sa.String(64)), sa.Column('description', sa.Text()), sa.Column('source', sa.String(256)), sa.Column('created_at', sa.DateTime()))
    op.create_table('regulatory_updates', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('title', sa.String(1024)), sa.Column('authority', sa.String(256)), sa.Column('publication_date', sa.DateTime()), sa.Column('summary', sa.Text()), sa.Column('impact_level', sa.String(64)))
    op.create_table('executive_reports', sa.Column('id', sa.UUID(), primary_key=True), sa.Column('title', sa.String(1024)), sa.Column('generated_at', sa.DateTime()), sa.Column('content', sa.Text()), sa.Column('metadata', sa.JSON()))


def downgrade():
    op.drop_table('executive_reports')
    op.drop_table('regulatory_updates')
    op.drop_table('risk_alerts')
    op.drop_table('market_trends')
    op.drop_table('customer_reviews')
    op.drop_table('news_articles')
    op.drop_table('competitors')
    op.drop_table('document_chunks')
    op.drop_table('documents')
