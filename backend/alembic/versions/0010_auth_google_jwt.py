"""auth google oauth + jwt

Revision ID: 0010_auth_google_jwt
Revises: 0009_workflow_runs
Create Date: 2026-06-02
"""

from alembic import op
import sqlalchemy as sa

revision = '0010_auth_google_jwt'
down_revision = '0009_workflow_runs'
branch_labels = None
depends_on = None


def upgrade():
    # ALTER existing users table to add required OAuth/JWT fields.
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('full_name', sa.String(length=120), nullable=True))
        batch_op.add_column(sa.Column('google_id', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('role', sa.String(length=50), nullable=False, server_default='Analyst'))
        batch_op.add_column(sa.Column('last_login_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')))

        # Unique constraint on google_id (Postgres allows multiple NULLs with UNIQUE).
        batch_op.create_unique_constraint('uq_users_google_id', ['google_id'])


def downgrade():
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_constraint('uq_users_google_id', type_='unique')
        batch_op.drop_column('is_active')
        batch_op.drop_column('last_login_at')
        batch_op.drop_column('google_id')
        batch_op.drop_column('full_name')
        # role column rollback intentionally omitted to avoid conflicts

