from __future__ import annotations

from dataclasses import dataclass, field

from iaea_engineering.models.decision import PumpDecisionResult
from iaea_engineering.models.enums import DecisionState, GovernancePosture


@dataclass
class PipelineMetricsCollector:
    decision_latency_ms: list[float] = field(default_factory=list)
    rule_execution_latency_ms: list[float] = field(default_factory=list)
    rule_trigger_counts: dict[str, int] = field(default_factory=dict)
    ruleset_version_usage: dict[str, int] = field(default_factory=dict)
    review_required_count: int = 0
    insufficient_data_count: int = 0
    decision_count: int = 0
    benchmark_total: int = 0
    benchmark_passed: int = 0

    def record_decision(self, *, latency_ms: float, result: PumpDecisionResult) -> None:
        self.decision_count += 1
        self.decision_latency_ms.append(latency_ms)
        self.ruleset_version_usage[result.ruleset_version] = self.ruleset_version_usage.get(result.ruleset_version, 0) + 1
        for rule_id in result.rules_triggered:
            self.rule_trigger_counts[rule_id] = self.rule_trigger_counts.get(rule_id, 0) + 1
        if result.decision_outcome.governance_posture in {GovernancePosture.REVIEW_REQUIRED, GovernancePosture.SPECIALIST_REVIEW_REQUIRED}:
            self.review_required_count += 1
        if result.decision_outcome.decision_state == DecisionState.INSUFFICIENT_DATA:
            self.insufficient_data_count += 1
        for warning in result.decision_outcome.warnings:
            if warning.startswith("rule_execution_latency_ms="):
                self.rule_execution_latency_ms.append(float(warning.split("=", 1)[1]))

    def record_benchmarks(self, *, total: int, passed: int) -> None:
        self.benchmark_total += total
        self.benchmark_passed += passed

    def snapshot(self) -> dict[str, object]:
        decision_avg = sum(self.decision_latency_ms) / len(self.decision_latency_ms) if self.decision_latency_ms else 0.0
        rule_avg = sum(self.rule_execution_latency_ms) / len(self.rule_execution_latency_ms) if self.rule_execution_latency_ms else 0.0
        benchmark_rate = self.benchmark_passed / self.benchmark_total if self.benchmark_total else 0.0
        return {
            "decision_latency": {"count": len(self.decision_latency_ms), "avg_ms": round(decision_avg, 3)},
            "rule_execution_latency": {"count": len(self.rule_execution_latency_ms), "avg_ms": round(rule_avg, 3)},
            "rule_trigger_counts": dict(sorted(self.rule_trigger_counts.items())),
            "review_required_frequency": {
                "count": self.review_required_count,
                "rate": round(self.review_required_count / self.decision_count, 4) if self.decision_count else 0.0,
            },
            "insufficient_data_frequency": {
                "count": self.insufficient_data_count,
                "rate": round(self.insufficient_data_count / self.decision_count, 4) if self.decision_count else 0.0,
            },
            "benchmark_pass_rate": {
                "passed": self.benchmark_passed,
                "total": self.benchmark_total,
                "rate": round(benchmark_rate, 4),
            },
            "ruleset_version_usage": dict(sorted(self.ruleset_version_usage.items())),
        }