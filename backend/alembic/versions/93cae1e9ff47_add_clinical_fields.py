"""add clinical fields: chief complaints, history, preventive aspects, vitals

Revision ID: 93cae1e9ff47
Revises: 4fb8d5c40af9
Create Date: 2026-07-02

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "93cae1e9ff47"
down_revision = "4fb8d5c40af9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("extractions", sa.Column("chief_complaints", sa.JSON(), nullable=False))
    op.add_column("extractions", sa.Column("history_of_illness", sa.Text(), nullable=True))
    op.add_column("extractions", sa.Column("preventive_aspects", sa.Text(), nullable=True))
    op.add_column("extractions", sa.Column("vitals_bp", sa.String(20), nullable=True))
    op.add_column("extractions", sa.Column("vitals_pulse", sa.String(20), nullable=True))
    op.add_column("extractions", sa.Column("vitals_temperature", sa.String(20), nullable=True))
    op.add_column("extractions", sa.Column("vitals_weight", sa.String(20), nullable=True))


def downgrade() -> None:
    op.drop_column("extractions", "vitals_weight")
    op.drop_column("extractions", "vitals_temperature")
    op.drop_column("extractions", "vitals_pulse")
    op.drop_column("extractions", "vitals_bp")
    op.drop_column("extractions", "preventive_aspects")
    op.drop_column("extractions", "history_of_illness")
    op.drop_column("extractions", "chief_complaints")
