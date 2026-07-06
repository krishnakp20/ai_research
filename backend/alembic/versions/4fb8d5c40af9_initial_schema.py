"""initial schema

Revision ID: 4fb8d5c40af9
Revises:
Create Date: 2026-07-01

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "4fb8d5c40af9"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "doctors",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("specialization", sa.String(120), nullable=True),
        sa.Column("registration_number", sa.String(64), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_doctors_email", "doctors", ["email"], unique=True)

    op.create_table(
        "patients",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("gender", sa.Enum("male", "female", "other", name="gender"), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )

    op.create_table(
        "consultations",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("patient_id", sa.CHAR(36), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("doctor_id", sa.CHAR(36), sa.ForeignKey("doctors.id"), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "created",
                "recording",
                "transcribing",
                "extracting",
                "review",
                "finalized",
                name="consultationstatus",
            ),
            nullable=False,
            server_default="created",
        ),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_consultations_patient_id", "consultations", ["patient_id"])
    op.create_index("ix_consultations_doctor_id", "consultations", ["doctor_id"])

    op.create_table(
        "transcript_segments",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("consultation_id", sa.CHAR(36), sa.ForeignKey("consultations.id"), nullable=False),
        sa.Column(
            "speaker",
            sa.Enum("doctor", "patient", "unknown", name="speaker"),
            nullable=False,
            server_default="unknown",
        ),
        sa.Column("speaker_channel", sa.Integer(), nullable=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("is_final", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("start_time", sa.Float(), nullable=False),
        sa.Column("end_time", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_transcript_segments_consultation_id", "transcript_segments", ["consultation_id"])

    op.create_table(
        "extractions",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("consultation_id", sa.CHAR(36), sa.ForeignKey("consultations.id"), nullable=False),
        sa.Column("symptoms", sa.JSON(), nullable=False),
        sa.Column("diagnosis", sa.Text(), nullable=True),
        sa.Column("tests", sa.JSON(), nullable=False),
        sa.Column("follow_up", sa.Text(), nullable=True),
        sa.Column("raw_llm_response", sa.JSON(), nullable=True),
        sa.Column("edited_by_doctor", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_extractions_consultation_id", "extractions", ["consultation_id"], unique=True)

    op.create_table(
        "medicines",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("extraction_id", sa.CHAR(36), sa.ForeignKey("extractions.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("dosage", sa.String(100), nullable=True),
        sa.Column("frequency", sa.String(100), nullable=True),
        sa.Column("duration", sa.String(100), nullable=True),
        sa.Column("instructions", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_medicines_extraction_id", "medicines", ["extraction_id"])

    op.create_table(
        "prescriptions",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("consultation_id", sa.CHAR(36), sa.ForeignKey("consultations.id"), nullable=False),
        sa.Column("pdf_path", sa.String(500), nullable=False),
        sa.Column("generated_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_prescriptions_consultation_id", "prescriptions", ["consultation_id"], unique=True)


def downgrade() -> None:
    op.drop_table("prescriptions")
    op.drop_table("medicines")
    op.drop_table("extractions")
    op.drop_table("transcript_segments")
    op.drop_table("consultations")
    op.drop_table("patients")
    op.drop_table("doctors")
