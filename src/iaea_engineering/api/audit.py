from __future__ import annotations

from datetime import UTC, date, datetime, time
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from iaea_engineering.audit.export_service import AuditExportSerializer
from iaea_engineering.audit.repository import AuditRepository
from iaea_engineering.models.audit import AuditExportPackage, AuditRecordSummaryPage, PumpDecisionAuditRecord
from iaea_engineering.models.enums import AuditSortField, GovernancePosture, PumpFamily, SortOrder


def create_audit_router() -> APIRouter:
    router = APIRouter(prefix="/audit", tags=["audit"])
    export_serializer = AuditExportSerializer()

    @router.get("/{decision_id}", response_model=PumpDecisionAuditRecord)
    def get_audit_record(decision_id: UUID, request: Request) -> PumpDecisionAuditRecord:
        repository: AuditRepository = request.app.state.audit_repository
        record = repository.get_by_decision_id(decision_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"no audit record found for decision_id {decision_id}",
            )
        return record

    @router.get("/{decision_id}/export", response_model=AuditExportPackage)
    def export_audit_record(
        decision_id: UUID,
        request: Request,
        response: Response,
        format: str = Query(default="json"),
        download: bool = Query(default=False),
    ) -> AuditExportPackage | JSONResponse | Response:
        if format not in {"json", "pdf"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="supported export formats are json and pdf",
            )

        repository: AuditRepository = request.app.state.audit_repository
        record = repository.get_by_decision_id(decision_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"no audit record found for decision_id {decision_id}",
            )

        if format == "pdf":
            artifact = export_serializer.serialize_pdf(record)
            disposition = "attachment" if download else "inline"
            return Response(
                content=artifact.content,
                media_type=artifact.media_type,
                headers={"Content-Disposition": f'{disposition}; filename="{artifact.filename}"'},
            )

        export_package = export_serializer.build_package(record)
        artifact = export_serializer.serialize_json(record)
        if download:
            return JSONResponse(
                content=jsonable_encoder(export_package),
                headers={"Content-Disposition": f'attachment; filename="{artifact.filename}"'},
            )

        response.headers["Content-Disposition"] = f'inline; filename="{artifact.filename}"'
        return export_package

    @router.get("", response_model=AuditRecordSummaryPage)
    def list_audit_records(
        request: Request,
        q: str | None = Query(default=None, min_length=1),
        ruleset_version: str | None = Query(default=None),
        governance_state: GovernancePosture | None = Query(default=None),
        recommended_family: PumpFamily | None = Query(default=None),
        created_after: datetime | date | None = Query(default=None),
        created_before: datetime | date | None = Query(default=None),
        sort_by: AuditSortField = Query(default=AuditSortField.CREATED_TIMESTAMP),
        sort_order: SortOrder = Query(default=SortOrder.DESC),
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
    ) -> AuditRecordSummaryPage:
        repository: AuditRepository = request.app.state.audit_repository
        return repository.list_summaries(
            q=q,
            ruleset_version=ruleset_version,
            governance_posture=governance_state,
            recommended_family=recommended_family,
            created_after=_normalize_created_after(created_after),
            created_before=_normalize_created_before(created_before),
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            page_size=page_size,
        )

    return router


def _normalize_created_after(value: datetime | date | None) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    return datetime.combine(value, time.min, tzinfo=UTC)


def _normalize_created_before(value: datetime | date | None) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    return datetime.combine(value, time.max, tzinfo=UTC)