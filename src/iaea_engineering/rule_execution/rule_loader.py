from __future__ import annotations

from pathlib import Path

import yaml

from iaea_engineering.rule_execution.models import RuleSet


def load_pump_rule_library_v1(rule_file: Path | None = None) -> RuleSet:
    resolved_path = rule_file or Path(__file__).resolve().parents[3] / "rules" / "pump_v1.yaml"
    with resolved_path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return RuleSet.model_validate(payload)
