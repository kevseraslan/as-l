"""preserve legacy created at columns

Revision ID: ff5ee7766d49
Revises: 09661db0fb3a
Create Date: 2026-12-20 18:51:48.143649

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'ff5ee7766d49'
down_revision = '09661db0fb3a'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('Notes', sa.Column('CreatedAt', sa.DateTime(), nullable=True))
    op.alter_column('Questions', 'created_at', new_column_name='CreatedAt')


def downgrade():
    op.alter_column('Questions', 'CreatedAt', new_column_name='created_at')
    op.drop_column('Notes', 'CreatedAt')
