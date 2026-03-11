from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from iaea_engineering.api.app import create_app


def test_audit_dashboard_endpoint_serves_ui(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'dashboard.db'}")
    client = TestClient(app)

    response = client.get("/dashboard/audit")

    assert response.status_code == 200
    assert "Audit Dashboard" in response.text
    assert "/dashboard/assets/dashboard.css" in response.text
    assert "/dashboard/assets/dashboard.js" in response.text
    assert "Decision Detail" in response.text
    assert "Total Records" in response.text
    assert "Rule Drill-Down" in response.text


def test_audit_dashboard_asset_endpoints_serve_split_files(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'dashboard_assets.db'}")
    client = TestClient(app)

    css_response = client.get("/dashboard/assets/dashboard.css")
    js_response = client.get("/dashboard/assets/dashboard.js")

    assert css_response.status_code == 200
    assert js_response.status_code == 200
    assert ".summaryRibbon" in css_response.text
    assert ".ruleCard" in css_response.text
    assert "loadDetail" in js_response.text
    assert "fetchCountForPosture" in js_response.text
    assert "/audit/${decisionId}" in js_response.text