"""Add durable recovery queue and invalidate legacy path-bearing links.

Revision ID: 8d14a7cbe921
Revises: 3c21b0a7d964
"""
from alembic import op
import sqlalchemy as sa

revision = '8d14a7cbe921'
down_revision = '3c21b0a7d964'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('RecoveryJobs',
        sa.Column('JobId', sa.Integer(), primary_key=True),
        sa.Column('Email', sa.String(320), nullable=True),
        sa.Column('Origin', sa.String(255), nullable=False),
        sa.Column('Status', sa.String(16), nullable=False),
        sa.Column('CreatedAt', sa.DateTime(), nullable=False),
        sa.Column('ClaimedAt', sa.DateTime(), nullable=True),
        sa.Column('FinishedAt', sa.DateTime(), nullable=True))
    op.create_index('ix_recovery_jobs_status_created', 'RecoveryJobs', ['Status', 'CreatedAt'])
    tokens = sa.table('PasswordResetTokens', sa.column('IsUsed', sa.Boolean()))
    op.execute(tokens.update().values(IsUsed=True))


def downgrade():
    bind = op.get_bind()
    jobs = sa.table('RecoveryJobs', sa.column('Status', sa.String()))
    pending = bind.execute(sa.select(sa.func.count()).select_from(jobs).where(jobs.c.Status.in_(['queued', 'processing']))).scalar_one()
    if pending:
        raise RuntimeError('Cannot downgrade with pending recovery jobs; resolve them first')
    op.drop_index('ix_recovery_jobs_status_created', table_name='RecoveryJobs')
    op.drop_table('RecoveryJobs')
