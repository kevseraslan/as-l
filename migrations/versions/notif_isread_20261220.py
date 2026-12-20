"""Add read state and question association to notifications.

Revision ID: notif_isread_20261220
Revises: 7772713f46a6
Create Date: 2026-12-20
"""
from alembic import op
import sqlalchemy as sa


revision = 'notif_isread_20261220'
down_revision = '7772713f46a6'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'Questions',
        sa.Column('CompletedAt', sa.DateTime(), nullable=True),
    )
    # `0` is valid as the SQL Server BIT and SQLite Boolean default. Existing
    # notifications remain unread after the column is introduced.
    op.add_column(
        'Notifications',
        sa.Column('IsRead', sa.Boolean(), nullable=False, server_default=sa.text('0')),
    )
    op.add_column(
        'Notifications',
        sa.Column('QuestionId', sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        'FK_Notifications_Questions_QuestionId',
        'Notifications',
        'Questions',
        ['QuestionId'],
        ['QuestionId'],
    )


def downgrade():
    op.drop_constraint('FK_Notifications_Questions_QuestionId', 'Notifications', type_='foreignkey')
    op.drop_column('Notifications', 'QuestionId')
    op.drop_column('Notifications', 'IsRead')
    op.drop_column('Questions', 'CompletedAt')
