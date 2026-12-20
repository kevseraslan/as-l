from alembic import op
import sqlalchemy as sa

revision = 'weekly_goals_20261220'
down_revision = 'quiz_attempts_20261220'
branch_labels = depends_on = None


def upgrade():
    op.create_table('WeeklyGoals',
        sa.Column('UserId', sa.Integer(), sa.ForeignKey('Users.UserId'), primary_key=True),
        sa.Column('Questions', sa.Integer(), nullable=False),
        sa.Column('Tasks', sa.Integer(), nullable=False))


def downgrade():
    op.drop_table('WeeklyGoals')
