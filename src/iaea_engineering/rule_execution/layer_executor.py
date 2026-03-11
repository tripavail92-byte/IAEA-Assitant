from __future__ import annotations

from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.enums import PumpFamily, RuleLayer
from iaea_engineering.models.trace import RuleLayerTrace, RuleTraceEntry
from iaea_engineering.rule_execution.aggregation import apply_support_delta, exclude_candidate, finalize_candidate_assessments
from iaea_engineering.rule_execution.conflict_resolution import borderline_decision
from iaea_engineering.rule_execution.models import ExecutionArtifacts, RuleDefinition

class LayerExecutor:
    def execute_layer(
        self,
        *,
        layer: RuleLayer,
        context: PumpDecisionContext,
        rules: list[RuleDefinition],
        artifacts: ExecutionArtifacts,
    ) -> None:
        triggered_rule_ids: list[str] = []
        layer_output_summary: list[str] = []
        governance_effect: list[str] = []

        for rule in rules:
            triggered = self._rule_matches(context, artifacts, rule)
            if triggered:
                self._apply_effects(artifacts, rule)
            artifacts.rule_trace.append(
                RuleTraceEntry(
                    rule_id=rule.rule_id,
                    rule_version=rule.rule_version,
                    rule_name=rule.rule_name,
                    rule_layer=rule.rule_layer,
                    rule_type=rule.rule_type,
                    rule_source=rule.rule_source,
                    evaluated=True,
                    triggered=triggered,
                    condition_summary=rule.condition_summary,
                    action_summary=rule.action_summary,
                    trace_text=rule.trace_text,
                )
            )
            if triggered:
                triggered_rule_ids.append(rule.rule_id)
                layer_output_summary.append(rule.trace_text)
                if rule.rule_type.value.endswith("trigger") or rule.rule_layer != RuleLayer.EQUIPMENT_DECISION:
                    governance_effect.append(rule.rule_id)

        artifacts.layer_trace.append(
            RuleLayerTrace(
                layer_name=layer,
                rules_evaluated_count=len(rules),
                rules_triggered_count=len(triggered_rule_ids),
                input_summary=[
                    f"decision_type={context.decision_context.decision_type.value}",
                    f"service_function={context.service_context.service_function.value}",
                    f"fluid_class={context.process_context.fluid_class.value}",
                ],
                layer_output_summary=layer_output_summary,
                governance_effect=governance_effect,
            )
        )

    def _rule_matches(self, context: PumpDecisionContext, artifacts: ExecutionArtifacts, rule: RuleDefinition) -> bool:
        all_conditions = all(self._evaluate_condition(context, artifacts, condition.path, condition.operator, condition.value) for condition in rule.conditions_all)
        any_conditions = True
        if rule.conditions_any:
            any_conditions = any(
                self._evaluate_condition(context, artifacts, condition.path, condition.operator, condition.value)
                for condition in rule.conditions_any
            )
        return all_conditions and any_conditions

    def _evaluate_condition(self, context: PumpDecisionContext, artifacts: ExecutionArtifacts, path: str, operator: str, expected):
        actual = self._resolve_value(context, artifacts, path)
        if operator == "eq":
            return actual == expected
        if operator == "neq":
            return actual != expected
        if operator == "in":
            return actual in expected
        if operator == "not_in":
            return actual not in expected
        if operator == "lt":
            return actual < expected
        if operator == "lte":
            return actual <= expected
        if operator == "gt":
            return actual > expected
        if operator == "gte":
            return actual >= expected
        if operator == "is_none":
            return actual is None
        if operator == "is_true":
            return bool(actual) is True
        if operator == "is_false":
            return bool(actual) is False
        raise ValueError(f"unsupported operator: {operator}")

    def _resolve_value(self, context: PumpDecisionContext, artifacts: ExecutionArtifacts, path: str):
        if path.startswith("derived."):
            return self._resolve_derived(context, artifacts, path.removeprefix("derived."))
        current = context
        for segment in path.split("."):
            current = getattr(current, segment)
            if hasattr(current, "value"):
                current = current.value
        return current

    def _resolve_derived(self, context: PumpDecisionContext, artifacts: ExecutionArtifacts, key: str):
        if key == "borderline_decision":
            return borderline_decision(finalize_candidate_assessments(artifacts.candidates))
        if key == "missing_flow_or_pressure":
            return context.process_context.flow_requirement is None or context.process_context.pressure_or_head_requirement is None
        if key == "evidence_support_incomplete":
            return True
        raise ValueError(f"unsupported derived path: {key}")

    def _apply_effects(self, artifacts: ExecutionArtifacts, rule: RuleDefinition) -> None:
        for effect in rule.effects:
            if effect.kind == "candidate_support":
                apply_support_delta(
                    artifacts.candidates[PumpFamily(effect.target)],
                    rule_id=rule.rule_id,
                    delta_name=str(effect.value),
                    note=effect.note or rule.trace_text,
                )
                continue
            if effect.kind == "exclude_candidate":
                exclude_candidate(
                    artifacts.candidates[PumpFamily(effect.target)],
                    rule_id=rule.rule_id,
                    reason=effect.note or rule.trace_text,
                )
                continue
            if effect.kind == "set_flag":
                setattr(artifacts, str(effect.target), bool(effect.value))
                continue
            if effect.kind == "append_warning":
                artifacts.warnings.append(str(effect.value))
                continue
            if effect.kind == "append_governance_note":
                artifacts.governance_notes.append(str(effect.value))
                continue
            if effect.kind == "append_evidence_gap":
                artifacts.evidence_gaps.append(str(effect.value))
                continue
            if effect.kind == "append_assumption":
                artifacts.assumptions.append(str(effect.value))
                continue
            raise ValueError(f"unsupported effect kind: {effect.kind}")
