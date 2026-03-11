from __future__ import annotations

from pathlib import Path

from pydantic import Field
import yaml

from iaea_engineering.models.base import EngineeringModel
from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.decision import PumpDecisionResult
from iaea_engineering.models.enums import DecisionState, GovernancePosture, PumpFamily
from iaea_engineering.observability.metrics import PipelineMetricsCollector
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


class BenchmarkCase(EngineeringModel):
    case_id: str
    description: str
    context: PumpDecisionContext
    expected_family: PumpFamily | None = None
    expected_posture: GovernancePosture | None = None
    expected_state: DecisionState | None = None
    expected_rules_triggered: list[str] = Field(default_factory=list)


class BenchmarkCaseResult(EngineeringModel):
    case_id: str
    passed: bool
    failure_reasons: list[str] = Field(default_factory=list)
    result: PumpDecisionResult


class BenchmarkRunSummary(EngineeringModel):
    total_cases: int
    passed_cases: int
    failed_cases: int
    case_results: list[BenchmarkCaseResult] = Field(default_factory=list)


class BenchmarkSuite(EngineeringModel):
    cases: list[BenchmarkCase] = Field(default_factory=list)


def load_benchmark_cases(case_file: Path | None = None) -> list[BenchmarkCase]:
    resolved_path = case_file or Path(__file__).resolve().parents[3] / "benchmarks" / "pump_v1.yaml"
    with resolved_path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}
    suite = BenchmarkSuite.model_validate(payload)
    return suite.cases


class BenchmarkRunner:
    def __init__(
        self,
        engine: RuleExecutionEngine | None = None,
        metrics_collector: PipelineMetricsCollector | None = None,
        benchmark_file: Path | None = None,
    ) -> None:
        self.engine = engine or RuleExecutionEngine()
        self.metrics_collector = metrics_collector
        self.benchmark_file = benchmark_file

    def default_cases(self) -> list[BenchmarkCase]:
        return load_benchmark_cases(self.benchmark_file)

    def run_all(self, cases: list[BenchmarkCase] | None = None) -> BenchmarkRunSummary:
        selected_cases = self.default_cases() if cases is None else cases
        case_results: list[BenchmarkCaseResult] = []
        for case in selected_cases:
            result = self.engine.execute(case.context)
            failure_reasons: list[str] = []
            if case.expected_family is not None and result.decision_outcome.recommended_family != case.expected_family:
                failure_reasons.append(
                    f"expected family {case.expected_family.value}, got {result.decision_outcome.recommended_family}"
                )
            if case.expected_posture is not None and result.decision_outcome.governance_posture != case.expected_posture:
                failure_reasons.append(
                    f"expected posture {case.expected_posture.value}, got {result.decision_outcome.governance_posture.value}"
                )
            if case.expected_state is not None and result.decision_outcome.decision_state != case.expected_state:
                failure_reasons.append(
                    f"expected state {case.expected_state.value}, got {result.decision_outcome.decision_state.value}"
                )
            for rule_id in case.expected_rules_triggered:
                if rule_id not in result.rules_triggered:
                    failure_reasons.append(f"missing expected rule {rule_id}")

            case_results.append(
                BenchmarkCaseResult(
                    case_id=case.case_id,
                    passed=not failure_reasons,
                    failure_reasons=failure_reasons,
                    result=result,
                )
            )

        passed_cases = sum(1 for case_result in case_results if case_result.passed)
        summary = BenchmarkRunSummary(
            total_cases=len(case_results),
            passed_cases=passed_cases,
            failed_cases=len(case_results) - passed_cases,
            case_results=case_results,
        )
        if self.metrics_collector is not None:
            self.metrics_collector.record_benchmarks(total=summary.total_cases, passed=summary.passed_cases)
        return summary
