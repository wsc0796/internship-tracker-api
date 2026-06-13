"""004_add_company_name_unique

Revision ID: 873bd7bb952d
Revises: 9929e621fe16
Create Date: 2026-06-13 18:35:22.076232

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '873bd7bb952d'
down_revision: Union[str, Sequence[str], None] = '9929e621fe16'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("companies") as batch_op:
        batch_op.create_unique_constraint("uq_company_name", ["name"])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("companies") as batch_op:
        batch_op.drop_constraint("uq_company_name", type_="unique")
