"""Persist issued quiz keys and final scores."""
from alembic import op
import sqlalchemy as sa

revision = 'quiz_attempts_20261220'
down_revision = 'notif_isread_20261220'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'QuizAttempts',
        sa.Column('AttemptId', sa.String(32), primary_key=True),
        sa.Column('UserId', sa.Integer(), sa.ForeignKey('Users.UserId', ondelete='CASCADE'), nullable=False),
        sa.Column('AnswerKey', sa.UnicodeText(), nullable=False),
        sa.Column('Answers', sa.String(5)),
        sa.Column('Score', sa.Integer()),
        sa.Column('CompletedAt', sa.DateTime()),
    )
    op.create_index('ix_quiz_history', 'QuizAttempts', ['UserId', 'CompletedAt'])


def downgrade():
    op.drop_table('QuizAttempts')
