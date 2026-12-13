"""Create phone number column for Users table

Revision ID: 10e1f95afeac
Revises: 
Create Date: 2026-12-13 18:21:06.259569

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '10e1f95afeac'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        table_name='users',
        column=sa.Column('phone_number', sa.String(14), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    pass
