"""add provider and base_url to jobs

Adds ``provider`` (string, nullable, default 'openai') and ``base_url``
(string, nullable) columns to the ``jobs`` table to support multi-provider
API key routing (OpenAI, xAI/Grok).

Revision ID: f1a2b3c4d5e6
Revises: e5c9b3a21d40
Create Date: 2026-07-20 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'f1a2b3c4d5e6'
down_revision = 'e5c9b3a21d40'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('provider', sa.String(length=32), nullable=True,
                      server_default='openai')
        )
        batch_op.add_column(
            sa.Column('base_url', sa.String(length=255), nullable=True)
        )


def downgrade():
    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.drop_column('base_url')
        batch_op.drop_column('provider')
