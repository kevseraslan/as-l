"""hash password reset capabilities and revoke existing links

Revision ID: 3c21b0a7d964
Revises: 1a6f227c1e7d
Create Date: 2026-12-20

Existing unexpired links are intentionally invalidated. Their old raw values
are replaced with SHA-256 digests before the column is renamed; they cannot be
used by the new application. No token value is emitted by this migration.
"""
import hashlib

from alembic import op
import sqlalchemy as sa


revision = '3c21b0a7d964'
down_revision = '1a6f227c1e7d'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tokens = sa.table(
        'PasswordResetTokens',
        sa.column('TokenId', sa.Integer()),
        sa.column('Token', sa.String()),
        sa.column('IsUsed', sa.Boolean()),
    )

    # One row at a time avoids logging values and keeps memory bounded.
    rows = bind.execute(sa.select(tokens.c.TokenId, tokens.c.Token)).yield_per(100)
    for token_id, raw_token in rows:
        digest = hashlib.sha256((raw_token or '').encode('utf-8')).hexdigest()
        bind.execute(
            tokens.update().where(tokens.c.TokenId == token_id).values(
                Token=digest,
                IsUsed=True,
            )
        )

    op.alter_column(
        'PasswordResetTokens', 'Token',
        new_column_name='TokenDigest',
        existing_type=sa.String(length=100),
        type_=sa.String(length=64),
        existing_nullable=False,
    )


def downgrade():
    # Raw capabilities cannot be recovered. Revoke all digest-era links before
    # renaming back so a rollback to old code cannot accept incompatible data.
    table = sa.table(
        'PasswordResetTokens',
        sa.column('IsUsed', sa.Boolean()),
    )
    op.execute(table.update().values(IsUsed=True))
    op.alter_column(
        'PasswordResetTokens', 'TokenDigest',
        new_column_name='Token',
        existing_type=sa.String(length=64),
        type_=sa.String(length=100),
        existing_nullable=False,
    )
