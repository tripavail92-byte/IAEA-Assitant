from __future__ import annotations

import os

from fastapi import FastAPI

from iaea_engineering.api.audit import create_audit_router
from iaea_engineering.api.dashboard import create_dashboard_router
from iaea_engineering.api.pump import create_pump_router
from iaea_engineering.audit.repository import SQLAuditRepository
from iaea_engineering.decision.pipeline import PumpDecisionPipeline
from iaea_engineering.observability.metrics import PipelineMetricsCollector


def create_app(*, database_url: str | None = None) -> FastAPI:
    app = FastAPI(title="IAEA Engineering Platform", version="0.1.0")
    audit_repository = SQLAuditRepository(database_url=database_url or os.getenv("IAEA_DATABASE_URL"))
    metrics_collector = PipelineMetricsCollector()
    app.state.audit_repository = audit_repository
    app.state.metrics_collector = metrics_collector
    app.state.pump_pipeline = PumpDecisionPipeline(audit_repository=audit_repository, metrics_collector=metrics_collector)
    app.include_router(create_audit_router())
    app.include_router(create_dashboard_router())
    app.include_router(create_pump_router())

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "iaea-engineering"}

    @app.get("/metrics")
    def metrics() -> dict[str, object]:
        return app.state.metrics_collector.snapshot()

    return app
