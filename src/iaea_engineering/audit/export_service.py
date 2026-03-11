from __future__ import annotations

import json
from dataclasses import dataclass
from io import BytesIO

from fastapi.encoders import jsonable_encoder
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from iaea_engineering.models.audit import AuditExportPackage, PumpDecisionAuditRecord


@dataclass(frozen=True)
class SerializedAuditExport:
    content: bytes
    media_type: str
    filename: str


class AuditExportSerializer:
    def __init__(self) -> None:
        styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            "AuditTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=4,
        )
        self.subtitle_style = ParagraphStyle(
            "AuditSubtitle",
            parent=styles["Heading3"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#7c2d12"),
            spaceAfter=12,
        )
        self.section_style = ParagraphStyle(
            "AuditSection",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=colors.HexColor("#7c2d12"),
            spaceBefore=12,
            spaceAfter=6,
            borderPadding=0,
        )
        self.body_style = ParagraphStyle(
            "AuditBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#1f2933"),
        )
        self.small_style = ParagraphStyle(
            "AuditSmall",
            parent=self.body_style,
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#52606d"),
        )
        self.kicker_style = ParagraphStyle(
            "AuditKicker",
            parent=self.small_style,
            fontName="Helvetica-Bold",
            textColor=colors.HexColor("#9a3412"),
            letterSpacing=0.7,
        )

    def build_package(self, record: PumpDecisionAuditRecord) -> AuditExportPackage:
        return AuditExportPackage(record=record)

    def serialize_json(self, record: PumpDecisionAuditRecord) -> SerializedAuditExport:
        package = self.build_package(record)
        content = json.dumps(jsonable_encoder(package), indent=2).encode("utf-8")
        return SerializedAuditExport(
            content=content,
            media_type="application/json",
            filename=f"audit_{record.audit_metadata.decision_id}.json",
        )

    def serialize_pdf(self, record: PumpDecisionAuditRecord) -> SerializedAuditExport:
        buffer = BytesIO()
        package = self.build_package(record)
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=0.6 * inch,
            rightMargin=0.6 * inch,
            topMargin=0.9 * inch,
            bottomMargin=0.7 * inch,
            title="Engineering Decision Package",
            pageCompression=0,
        )
        story = self._build_story(record, package)
        doc.build(story, onFirstPage=self._draw_page_chrome, onLaterPages=self._draw_page_chrome)
        return SerializedAuditExport(
            content=buffer.getvalue(),
            media_type="application/pdf",
            filename=f"audit_{record.audit_metadata.decision_id}.pdf",
        )

    def _build_story(self, record: PumpDecisionAuditRecord, package: AuditExportPackage) -> list:
        context = record.normalized_context_snapshot
        triggered_rule_ids = [trace.rule_id for trace in record.rule_execution_trace if trace.triggered]
        layer_effects = [
            effect
            for trace in record.layer_execution_trace
            for effect in trace.governance_effect
        ]
        evidence_sources = [evidence.source_document for evidence in record.evidence_bundle.evidence_objects]

        story = [
            self._brand_banner(),
            Paragraph("Engineering Decision Package", self.title_style),
            Paragraph("IAEA Engineering Decision Engine", self.subtitle_style),
            Paragraph("OPERATIONS EXPORT", self.kicker_style),
            Spacer(1, 0.08 * inch),
            self._section_heading("Title Block"),
            self._key_value_table(
                [
                    ("Decision ID", str(record.audit_metadata.decision_id)),
                    ("Decision Type", record.audit_metadata.decision_type.value),
                    ("Object Class", record.audit_metadata.object_class.value),
                    ("Ruleset Version", record.configuration_snapshot.ruleset_version),
                    ("Engine Version", record.configuration_snapshot.decision_engine_version or "unknown"),
                    ("Timestamp", record.audit_metadata.created_timestamp.isoformat()),
                ]
            ),
            self._section_heading("Request Summary"),
            self._key_value_table(
                [
                    ("Raw User Request", record.request_snapshot.raw_user_request),
                    ("Interaction Mode", record.request_snapshot.interaction_mode),
                    ("Session ID", str(record.audit_metadata.session_id)),
                    ("Request Source", record.request_snapshot.request_source),
                ],
                first_col_width=1.7 * inch,
                second_col_width=5.9 * inch,
            ),
            self._section_heading("Normalized Engineering Context"),
            self._key_value_table(
                [
                    ("Facility Context", self._join_values([context.facility_context.facility_type.value, context.facility_context.lifecycle_phase.value])),
                    ("System Context", self._join_values([context.system_context.system_name, context.system_context.subsystem_name, context.system_context.system_function.value])),
                    ("Service Context", self._join_values([context.service_context.service_function.value, context.service_context.duty_profile.value, context.service_context.required_flow_behavior.value])),
                    ("Process Context", self._join_values([f"fluid={context.process_context.fluid_class.value}", f"raw={context.process_context.fluid_description_raw}", f"viscosity_cp={context.process_context.viscosity_cp}", f"temperature_c={context.process_context.temperature_c}"])),
                    ("Nuclear Constraint Context", self._join_values([context.nuclear_constraint_context.safety_class.value, context.nuclear_constraint_context.leakage_tolerance.value, context.nuclear_constraint_context.radiation_environment.value, context.nuclear_constraint_context.seismic_or_eq_requirement.value])),
                ],
                first_col_width=2.0 * inch,
                second_col_width=5.6 * inch,
            ),
            self._section_heading("Decision Outcome"),
            self._key_value_table(
                [
                    ("Recommended Family", self._enum_or_none(record.decision_outcome.recommended_family)),
                    ("Alternative Families", self._join_values(family.value for family in record.decision_outcome.alternative_families_considered)),
                    ("Governance Posture", record.decision_outcome.governance_posture.value),
                    ("Review Required", self._yes_no(record.review_lifecycle.review_required)),
                    ("Assumptions", self._join_values(record.decision_outcome.assumptions)),
                    ("Warnings", self._join_values(record.decision_outcome.warnings)),
                    ("Next Action", record.decision_outcome.next_action or "none"),
                ]
            ),
            self._section_heading("Rule Trace Summary"),
            self._key_value_table(
                [
                    ("Rules Evaluated", str(len(record.rule_execution_trace))),
                    ("Rules Triggered", self._join_values(triggered_rule_ids)),
                    ("Layer Effects", self._join_values(layer_effects)),
                ]
            ),
            self._section_heading("Evidence Section"),
            self._key_value_table(
                [
                    ("Standards References", self._join_values(record.governance_layer_outputs.standards_compliance.standards_flags)),
                    ("Evidence Sources", self._join_values(evidence_sources)),
                    ("Supporting Logic", self._join_values(record.decision_outcome.selection_basis or record.decision_outcome.validation_basis)),
                ]
            ),
            self._section_heading("Review Status"),
            self._key_value_table(
                [
                    ("Review Required", self._yes_no(record.review_lifecycle.review_required)),
                    ("Specialist Review Required", self._yes_no(record.review_lifecycle.specialist_review_required)),
                    ("Evidence Gaps", self._join_values(gap.description for gap in record.evidence_bundle.evidence_gaps)),
                    ("Review Notes", self._join_values(record.review_lifecycle.review_notes)),
                ]
            ),
            Spacer(1, 0.18 * inch),
            self._section_heading("Metadata Footer"),
            self._key_value_table(
                [
                    ("Ruleset Version", record.configuration_snapshot.ruleset_version),
                    ("Engine Version", record.configuration_snapshot.decision_engine_version or "unknown"),
                    ("Audit Record ID", str(record.audit_metadata.audit_record_id)),
                    ("Export Timestamp", package.exported_at.isoformat()),
                ]
            ),
        ]
        return story

    def _brand_banner(self) -> Table:
        table = Table(
            [[
                Paragraph("<b>IAEA</b><br/>Engineering Decision Engine", self.body_style),
                Paragraph("Governed engineering operations package", self.small_style),
            ]],
            colWidths=[2.15 * inch, 4.95 * inch],
            hAlign="LEFT",
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff3e8")),
                    ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#d97706")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.0, colors.white),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        return table

    def _section_heading(self, text: str) -> Paragraph:
        return Paragraph(f"<u>{text}</u>", self.section_style)

    def _key_value_table(
        self,
        rows: list[tuple[str, str]],
        *,
        first_col_width: float = 1.6 * inch,
        second_col_width: float = 6.0 * inch,
    ) -> Table:
        data = [
            [Paragraph(f"<b>{label}</b>", self.body_style), Paragraph(value or "none", self.body_style)]
            for label, value in rows
        ]
        table = Table(data, colWidths=[first_col_width, second_col_width], hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.55, colors.HexColor("#d9c7af")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#eadfce")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#fbf7f1")),
                    ("ROWBACKGROUNDS", (1, 0), (-1, -1), [colors.white, colors.HexColor("#fffdf9")]),
                ]
            )
        )
        return table

    def _join_values(self, values) -> str:
        normalized = [str(value) for value in values if value not in (None, "", [], ())]
        return ", ".join(normalized) if normalized else "none"

    def _yes_no(self, value: bool) -> str:
        return "yes" if value else "no"

    def _enum_or_none(self, value) -> str:
        return "none" if value is None else value.value

    def _draw_page_chrome(self, canvas, doc) -> None:
        canvas.saveState()
        width, height = letter
        canvas.setStrokeColor(colors.HexColor("#d9c7af"))
        canvas.setLineWidth(0.6)
        canvas.line(doc.leftMargin, height - 36, width - doc.rightMargin, height - 36)
        canvas.line(doc.leftMargin, 34, width - doc.rightMargin, 34)
        canvas.setFillColor(colors.HexColor("#fff3e8"))
        canvas.rect(doc.leftMargin, height - 31, 115, 14, fill=1, stroke=0)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(colors.HexColor("#7c2d12"))
        canvas.drawString(doc.leftMargin + 6, height - 27, "IAEA ENGINEERING")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#52606d"))
        canvas.drawRightString(width - doc.rightMargin, height - 28, "Engineering Decision Package")
        canvas.drawString(doc.leftMargin, 22, "Governed audit export")
        canvas.drawRightString(width - doc.rightMargin, 22, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()