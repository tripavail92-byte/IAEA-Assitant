from __future__ import annotations

from pathlib import Path

from iaea_engineering.benchmarks.runner import BenchmarkRunner, load_benchmark_cases
from iaea_engineering.observability.metrics import PipelineMetricsCollector


def test_default_benchmarks_pass() -> None:
    summary = BenchmarkRunner().run_all()

    assert summary.failed_cases == 0
    assert summary.passed_cases == summary.total_cases


def test_benchmark_runner_updates_metrics() -> None:
    metrics = PipelineMetricsCollector()
    summary = BenchmarkRunner(metrics_collector=metrics).run_all()

    snapshot = metrics.snapshot()
    assert summary.failed_cases == 0
    assert snapshot["benchmark_pass_rate"]["passed"] == summary.passed_cases
    assert snapshot["benchmark_pass_rate"]["total"] == summary.total_cases


def test_benchmark_runner_loads_cases_from_yaml(tmp_path: Path) -> None:
    benchmark_file = tmp_path / "benchmarks.yaml"
    benchmark_file.write_text(
        "cases:\n"
        "  - case_id: BM-CUSTOM\n"
        "    description: custom coolant circulation case\n"
        "    context:\n"
        "      request_context:\n"
        "        raw_user_request: benchmark request\n"
        "      decision_context:\n"
        "        decision_type: pump_selection\n"
        "      service_context:\n"
        "        service_function: circulation\n"
        "        duty_profile: continuous\n"
        "      process_context:\n"
        "        fluid_description_raw: coolant\n"
        "        fluid_class: coolant_like\n"
        "        viscosity_cp: 1.2\n"
        "        temperature_c: 35.0\n"
        "      decision_completeness:\n"
        "        mandatory_fields_complete: true\n"
        "        minimum_context_ready: true\n"
        "        missing_required_fields: []\n"
        "    expected_family: centrifugal_pump\n"
        "    expected_posture: autonomous\n"
        "    expected_state: complete\n"
        "    expected_rules_triggered:\n"
        "      - R-PUMP-ED-001\n",
        encoding="utf-8",
    )

    cases = load_benchmark_cases(benchmark_file)
    summary = BenchmarkRunner(benchmark_file=benchmark_file).run_all()

    assert len(cases) == 1
    assert cases[0].case_id == "BM-CUSTOM"
    assert summary.total_cases == 1
    assert summary.failed_cases == 0
