from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from iaea_engineering.api.app import create_app


def test_pump_decision_endpoint_returns_result_and_stores_audit(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'api.db'}")
    client = TestClient(app)

    response = client.post(
        "/pump/decision",
        json={
            "user_message": "Select a pump for continuous coolant circulation at 80 C and 1.5 cP.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["decision_outcome"]["recommended_family"] == "centrifugal_pump"
    assert len(app.state.audit_repository.list_all()) == 1


def test_pump_decision_endpoint_rejects_incomplete_input(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'api_incomplete.db'}")
    client = TestClient(app)

    response = client.post(
        "/pump/decision",
        json={
            "user_message": "Validate a pump for chemical dosing.",
        },
    )

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert "missing_required_fields" in detail
    assert detail["missing_required_fields"]


def test_metrics_endpoint_reports_pipeline_usage(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'metrics.db'}")
    client = TestClient(app)

    client.post(
        "/pump/decision",
        json={"user_message": "Select a pump for continuous coolant circulation at 80 C and 1.5 cP."},
    )

    response = client.get("/metrics")

    assert response.status_code == 200
    payload = response.json()
    assert payload["decision_latency"]["count"] == 1
    assert payload["ruleset_version_usage"]["1.0.0"] == 1


def test_audit_endpoint_returns_record_by_decision_id(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_lookup.db'}")
    client = TestClient(app)

    create_response = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )

    decision_id = create_response.json()["decision_id"]
    response = client.get(f"/audit/{decision_id}")

    assert create_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["audit_metadata"]["decision_id"] == decision_id


def test_audit_endpoint_supports_filter_queries(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_filters.db'}")
    client = TestClient(app)

    autonomous = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )
    review = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "chemical_injection",
                "duty_profile": "precision_dosing",
                "fluid_description_raw": "chemical",
                "fluid_class": "chemical",
                "viscosity_cp": 10.0,
                "temperature_c": 25.0,
                "leakage_tolerance": "low",
            },
        },
    )

    version_response = client.get("/audit", params={"ruleset_version": "1.0.0"})
    review_response = client.get("/audit", params={"governance_state": "review_required"})

    assert autonomous.status_code == 200
    assert review.status_code == 200
    assert version_response.status_code == 200
    assert review_response.status_code == 200
    version_payload = version_response.json()
    review_payload = review_response.json()

    assert version_payload["total_count"] == 2
    assert version_payload["page"] == 1
    assert version_payload["page_size"] == 20
    assert len(version_payload["items"]) == 2
    assert "normalized_context_snapshot" not in version_payload["items"][0]
    assert [record["decision_id"] for record in review_payload["items"]] == [review.json()["decision_id"]]


def test_audit_endpoint_supports_pagination(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_pagination.db'}")
    client = TestClient(app)

    first = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant-a",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )
    second = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "bulk_transfer",
                "duty_profile": "continuous",
                "fluid_description_raw": "chemical-b",
                "fluid_class": "chemical",
                "viscosity_cp": 150.0,
                "temperature_c": 35.0,
            },
        },
    )

    page_one = client.get("/audit", params={"page": 1, "page_size": 1})
    page_two = client.get("/audit", params={"page": 2, "page_size": 1})

    assert first.status_code == 200
    assert second.status_code == 200
    assert page_one.status_code == 200
    assert page_two.status_code == 200

    page_one_payload = page_one.json()
    page_two_payload = page_two.json()

    assert page_one_payload["total_count"] == 2
    assert page_one_payload["total_pages"] == 2
    assert len(page_one_payload["items"]) == 1
    assert len(page_two_payload["items"]) == 1
    assert page_one_payload["items"][0]["decision_id"] != page_two_payload["items"][0]["decision_id"]


def test_audit_endpoint_supports_sorting_and_structured_search(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_sort_search.db'}")
    client = TestClient(app)

    first = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )
    second = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "bulk_transfer",
                "duty_profile": "continuous",
                "fluid_description_raw": "chemical",
                "fluid_class": "chemical",
                "viscosity_cp": 140.0,
                "temperature_c": 33.0,
            },
        },
    )

    asc_response = client.get(
        "/audit",
        params={"sort_by": "created_timestamp", "sort_order": "asc"},
    )
    family_response = client.get(
        "/audit",
        params={"recommended_family": "positive_displacement_pump"},
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert asc_response.status_code == 200
    assert family_response.status_code == 200
    assert [item["decision_id"] for item in asc_response.json()["items"]] == [
        first.json()["decision_id"],
        second.json()["decision_id"],
    ]
    assert [item["decision_id"] for item in family_response.json()["items"]] == [
        second.json()["decision_id"]
    ]


def test_audit_endpoint_supports_date_filters(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_date_filters.db'}")
    client = TestClient(app)

    client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )

    same_day = client.get("/audit", params={"created_after": "2026-01-01", "created_before": "2026-12-31"})
    future_window = client.get("/audit", params={"created_after": "2030-01-01"})

    assert same_day.status_code == 200
    assert future_window.status_code == 200
    assert same_day.json()["total_count"] == 1
    assert future_window.json()["total_count"] == 0


def test_audit_export_endpoint_returns_downloadable_json(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_export.db'}")
    client = TestClient(app)

    created = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )

    decision_id = created.json()["decision_id"]
    export_response = client.get(f"/audit/{decision_id}/export", params={"download": "true"})

    assert created.status_code == 200
    assert export_response.status_code == 200
    assert export_response.headers["content-disposition"] == f'attachment; filename="audit_{decision_id}.json"'
    payload = export_response.json()
    assert payload["export_format"] == "json"
    assert payload["record"]["audit_metadata"]["decision_id"] == decision_id


def test_audit_export_endpoint_returns_pdf(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_export_pdf.db'}")
    client = TestClient(app)

    created = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "circulation",
                "duty_profile": "continuous",
                "fluid_description_raw": "coolant",
                "fluid_class": "coolant_like",
                "viscosity_cp": 1.0,
                "temperature_c": 30.0,
            },
        },
    )

    decision_id = created.json()["decision_id"]
    response = client.get(f"/audit/{decision_id}/export", params={"format": "pdf", "download": "true"})

    assert created.status_code == 200
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"] == f'attachment; filename="audit_{decision_id}.pdf"'
    assert response.content.startswith(b"%PDF")


def test_audit_endpoint_supports_free_text_search(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_text_search.db'}")
    client = TestClient(app)

    dosing = client.post(
        "/pump/decision",
        json={
            "decision_type": "pump_selection",
            "structured_intake": {
                "service_function": "chemical_injection",
                "duty_profile": "precision_dosing",
                "fluid_description_raw": "chemical",
                "fluid_class": "chemical",
                "viscosity_cp": 10.0,
                "temperature_c": 25.0,
                "leakage_tolerance": "low",
            },
        },
    )

    family_response = client.get("/audit", params={"q": "diaphragm_metering_pump"})
    rule_response = client.get("/audit", params={"q": "R-PUMP-ED-002 diaphragm_metering_pump"})

    assert dosing.status_code == 200
    assert family_response.status_code == 200
    assert rule_response.status_code == 200
    assert [item["decision_id"] for item in family_response.json()["items"]] == [
        dosing.json()["decision_id"]
    ]
    assert [item["decision_id"] for item in rule_response.json()["items"]] == [
        dosing.json()["decision_id"]
    ]


def test_audit_endpoint_returns_not_found_for_unknown_decision(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'audit_missing.db'}")
    client = TestClient(app)

    response = client.get("/audit/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
