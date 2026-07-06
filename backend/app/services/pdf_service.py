"""Renders a confirmed extraction into an OPD-style prescription PDF."""

from __future__ import annotations

import os
from datetime import date, datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.core.config import Settings
from app.models.consultation import Consultation
from app.models.doctor import Doctor
from app.models.extraction import Extraction
from app.models.patient import Patient

_PAGE_WIDTH_USABLE = A4[0] - 2 * 20 * mm


def _age_years(date_of_birth: date | None) -> str:
    if date_of_birth is None:
        return "-"
    today = date.today()
    years = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    return str(years)


class PrescriptionPDFService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        os.makedirs(settings.PRESCRIPTION_STORAGE_DIR, exist_ok=True)

        styles = getSampleStyleSheet()
        self._clinic_name_style = ParagraphStyle(
            "ScribeClinicName", parent=styles["Heading1"], fontSize=18, spaceAfter=0
        )
        self._label_style = ParagraphStyle(
            "ScribeLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, spaceAfter=1
        )
        self._body_style = ParagraphStyle("ScribeBody", parent=styles["Normal"], fontSize=10, spaceAfter=6)
        self._info_style = ParagraphStyle("ScribeInfo", parent=styles["Normal"], fontSize=9, spaceAfter=2)
        self._footer_style = ParagraphStyle(
            "ScribeFooter", parent=styles["Normal"], fontSize=8, textColor=colors.grey, alignment=1
        )
        self._sig_style = ParagraphStyle("ScribeSig", parent=styles["Normal"], fontSize=9, alignment=2)
        self._sig_bold_style = ParagraphStyle(
            "ScribeSigBold", parent=self._sig_style, fontName="Helvetica-Bold", fontSize=10
        )

    def generate(
        self,
        consultation: Consultation,
        patient: Patient,
        doctor: Doctor,
        extraction: Extraction,
    ) -> str:
        """Renders the PDF to disk and returns its path."""

        file_path = os.path.join(self._settings.PRESCRIPTION_STORAGE_DIR, f"{consultation.id}.pdf")

        doc = SimpleDocTemplate(
            file_path, pagesize=A4, topMargin=15 * mm, bottomMargin=15 * mm, leftMargin=20 * mm, rightMargin=20 * mm
        )
        story: list = []

        story.extend(self._build_header())
        story.extend(self._build_info_bar(consultation, patient, doctor))
        story.append(Spacer(1, 4 * mm))
        story.append(self._build_body_table(extraction))
        story.append(Spacer(1, 10 * mm))
        story.extend(self._build_signature_block(doctor))
        story.append(Spacer(1, 6 * mm))
        story.extend(self._build_footer())

        doc.build(story)
        return file_path

    def _build_header(self) -> list:
        return [
            Paragraph(self._settings.CLINIC_NAME, self._clinic_name_style),
            Spacer(1, 2 * mm),
            HRFlowable(width="100%", thickness=1, color=colors.black),
            Spacer(1, 3 * mm),
        ]

    def _build_info_bar(self, consultation: Consultation, patient: Patient, doctor: Doctor) -> list:
        today = datetime.now(timezone.utc).strftime("%d %b %Y")
        gender = patient.gender.value.title() if patient.gender else "-"
        rows = [
            [
                Paragraph(f"<b>Date:</b> {today}", self._info_style),
                Paragraph(f"<b>Patient:</b> {patient.full_name}", self._info_style),
                Paragraph(f"<b>Doctor:</b> {doctor.full_name}", self._info_style),
            ],
            [
                Paragraph(f"<b>OPD Ref:</b> {consultation.id[:8].upper()}", self._info_style),
                Paragraph(f"<b>Age / Gender:</b> {_age_years(patient.date_of_birth)} / {gender}", self._info_style),
                Paragraph(f"<b>Speciality:</b> {doctor.specialization or '-'}", self._info_style),
            ],
        ]
        col_width = _PAGE_WIDTH_USABLE / 3
        table = Table(rows, colWidths=[col_width, col_width, col_width])
        table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        return [table]

    def _build_body_table(self, extraction: Extraction) -> Table:
        left_col_width = _PAGE_WIDTH_USABLE * 0.60
        right_col_width = _PAGE_WIDTH_USABLE * 0.40

        left = [self._build_clinical_notes(extraction)]
        right: list = [self._build_vitals_box(extraction)]
        if extraction.medicines:
            right.append(Spacer(1, 4 * mm))
            right.append(self._build_rx(extraction))

        table = Table([[left, right]], colWidths=[left_col_width, right_col_width])
        table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    # Vertical divider between the notes column and the vitals/Rx
                    # column, mirroring the ruled two-column layout on the reference.
                    ("LINEAFTER", (0, 0), (0, 0), 0.75, colors.grey),
                    ("LEFTPADDING", (0, 0), (0, 0), 0),
                    ("RIGHTPADDING", (0, 0), (0, 0), 6 * mm),
                    ("LEFTPADDING", (1, 0), (1, 0), 6 * mm),
                ]
            )
        )
        return table

    def _build_clinical_notes(self, extraction: Extraction) -> Table:
        # Each field is two stacked rows — label, then a ruled line below the
        # content — mirroring the reference form's fill-in-the-blank sections,
        # rather than a plain stack of paragraphs.
        fields = [
            ("Chief Complaints", ", ".join(extraction.chief_complaints)),
            ("History of Past Illness / Drug / Allergy", extraction.history_of_illness),
            ("Symptoms", ", ".join(extraction.symptoms)),
            ("Systemic Examination & Provisional Diagnosis", extraction.diagnosis),
            ("Investigation Plan", ", ".join(extraction.tests)),
            ("Preventive Aspects", extraction.preventive_aspects),
            ("Review Date / After Day(s)", extraction.follow_up),
        ]

        rows: list = []
        ruled_row_indices: list[int] = []
        for label, value in fields:
            rows.append([Paragraph(label, self._label_style)])
            content = Paragraph(value, self._body_style) if value else Spacer(1, 5 * mm)
            rows.append([content])
            ruled_row_indices.append(len(rows) - 1)

        table_width = _PAGE_WIDTH_USABLE * 0.60
        table = Table(rows, colWidths=[table_width])
        style_commands = [
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ]
        for row_index in ruled_row_indices:
            style_commands.append(("LINEBELOW", (0, row_index), (-1, row_index), 0.5, colors.lightgrey))
        table.setStyle(TableStyle(style_commands))
        return table

    def _build_vitals_box(self, extraction: Extraction) -> Table:
        rows = [
            ["VITALS", ""],
            ["BP", extraction.vitals_bp or "-"],
            ["Pulse", extraction.vitals_pulse or "-"],
            ["Temp", extraction.vitals_temperature or "-"],
            ["Weight", extraction.vitals_weight or "-"],
        ]
        table = Table(rows, colWidths=[25 * mm, 30 * mm])
        table.setStyle(
            TableStyle(
                [
                    ("SPAN", (0, 0), (1, 0)),
                    ("ALIGN", (0, 0), (1, 0), "CENTER"),
                    ("FONTNAME", (0, 0), (1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BACKGROUND", (0, 0), (1, 0), colors.whitesmoke),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        return table

    def _build_rx(self, extraction: Extraction) -> Table:
        # Narrow right column (~40% of page width) can't fit a readable 5-column
        # table, so medicines are a wrapped, stacked list instead — closer to
        # how a handwritten Rx reads anyway. Boxed to match the reference's
        # prominent Rx section.
        rows: list = [[Paragraph("R⁄ Medicines", self._label_style)]]
        for index, med in enumerate(extraction.medicines, start=1):
            details = " · ".join(part for part in [med.dosage, med.frequency, med.duration] if part)
            text = f"<b>{index}. {med.name}</b>"
            if details:
                text += f"<br/>{details}"
            if med.instructions:
                text += f"<br/><i>{med.instructions}</i>"
            rows.append([Paragraph(text, self._info_style)])

        table_width = _PAGE_WIDTH_USABLE * 0.40 - 6 * mm
        table = Table(rows, colWidths=[table_width])
        table.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.75, colors.grey),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.75, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return table

    def _build_signature_block(self, doctor: Doctor) -> list:
        lines = [Paragraph(doctor.full_name, self._sig_bold_style)]
        if doctor.specialization:
            lines.append(Paragraph(doctor.specialization, self._sig_style))
        if doctor.registration_number:
            lines.append(Paragraph(f"Regd. No.: {doctor.registration_number}", self._sig_style))
        lines.append(Paragraph(self._settings.CLINIC_NAME, self._sig_style))
        return lines

    def _build_footer(self) -> list:
        return [
            HRFlowable(width="100%", thickness=0.5, color=colors.grey),
            Spacer(1, 2 * mm),
            Paragraph(self._settings.CLINIC_TAGLINE, self._footer_style),
            Paragraph(self._settings.CLINIC_ADDRESS, self._footer_style),
        ]
