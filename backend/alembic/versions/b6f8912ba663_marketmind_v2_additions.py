"""marketmind_v2_additions

Revision ID: b6f8912ba663
Revises: 0010_auth_google_jwt
Create Date: 2026-06-03 23:19:31.344981
"""

# revision identifiers, used by Alembic.
revision = 'b6f8912ba663'
down_revision = '0010_auth_google_jwt'
branch_labels = None
depends_on = None

from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'agent_recommendations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('agent_source', sa.String(length=128), nullable=False),
        sa.Column('recommendation_text', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=40), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('metadata', sa.JSON(), nullable=True)
    )

def downgrade():
    op.drop_table('agent_recommendations')
