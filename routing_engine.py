"""Portfolio adaptation of the original routing decision engine.
Returns decisions only; no panel or model is invoked. All rates are synthetic.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

from routing_config import RoutingConfig, classify_domain


# ── Decision record ────────────────────────────────────────────────────────
@dataclass
class RoutingDecision:
    domain: str
    branch: str                          # "cheap_default" | "budget_panel" | "manual_suggest" | "never_downgrade_hold"
    selected_model: str
    budget_panel_used: Optional[str] = None
    panel_cost_estimate: Optional[float] = None
    manual_suggestion: Optional[str] = None
    suggestion_auto_taken: bool = False
    never_downgrade_respected: bool = False
    fail_cheap: bool = False
    error: Optional[str] = None
    decision_log: str = ""


def format_decision_log(decision: RoutingDecision) -> str:
    """Return a structured routing-decision log line."""
    parts = [
        f"domain={decision.domain}",
        f"branch={decision.branch}",
        f"model={decision.selected_model}",
    ]
    if decision.budget_panel_used:
        parts.append(f"panel={decision.budget_panel_used}")
    if decision.panel_cost_estimate is not None:
        parts.append(f"panel_cost=${decision.panel_cost_estimate:.4f}")
    if decision.manual_suggestion:
        parts.append(f"suggest={decision.manual_suggestion}")
    if decision.never_downgrade_respected:
        parts.append("never_downgrade=true")
    if decision.fail_cheap:
        parts.append("fail_cheap=true")
    return " | ".join(parts)


# Synthetic demo rates, not vendor pricing.
_MODEL_COST_PER_1K_IN = {"mock-fast": 0.001, "mock-review": 0.002}


def panel_cost(members: list[str], in_tokens: int = 2000, out_tokens: int = 1000) -> float:
    total = 0.0
    for model in members:
        rate_in = _MODEL_COST_PER_1K_IN.get(model, 0.001)
        rate_out = rate_in * 2  # rough: output ~2x input
        total += (in_tokens / 1000) * rate_in + (out_tokens / 1000) * rate_out
    # Synthetic coordination overhead
    total += 0.0005
    return total


# ── Core routing logic ─────────────────────────────────────────────────────
def route_message(
    message: str,
    config: RoutingConfig,
    *,
    force_escalate: bool = False,
    force_fail: bool = False,
    force_domain: Optional[str] = None,
) -> RoutingDecision:
    # Step 0: Fail-cheap invariant — any error → cheap fallback
    if force_fail:
        return RoutingDecision(
            domain=force_domain or "general_fallback",
            branch="fail_cheap",
            selected_model="mock-fast",
            fail_cheap=True,
            error="forced failure — fell back to cheap default",
        )

    # Step 1: Triage / classify
    domain_id = force_domain or classify_domain(message)
    domain = config.domains.get(domain_id)

    # Step 2: never_downgrade check
    if domain and domain.never_downgrade:
        # Must stay on premium default, never downgrade to budget tier
        return RoutingDecision(
            domain=domain_id,
            branch="never_downgrade_hold",
            selected_model=domain.default_model,
            never_downgrade_respected=True,
            manual_suggestion=domain.manual_suggest,
            suggestion_auto_taken=False,
        )

    # Step 2b: If no domain found, use general_fallback cheap default
    if domain is None:
        return RoutingDecision(
            domain="general_fallback",
            branch="cheap_default",
            selected_model="mock-fast",
        )

    # Step 3: Check escalation criteria
    escalation_needed = force_escalate

    if escalation_needed and domain.escalation_panel and domain.panel_members:
        # Estimate a demo panel without invoking it.
        cost = panel_cost(domain.panel_members)
        panel_name = domain.escalation_panel

        # Record a manual suggestion without executing it.
        suggestion = domain.manual_suggest
        suggestion_auto_taken = False  # NEVER auto-take top-shelf

        return RoutingDecision(
            domain=domain_id,
            branch="budget_panel",
            selected_model=domain.panel_members[0],
            budget_panel_used=panel_name,
            panel_cost_estimate=cost,
            manual_suggestion=suggestion,
            suggestion_auto_taken=False,  # critical invariant
        )

    # Step 4: Cheap default dispatch
    return RoutingDecision(
        domain=domain_id,
        branch="cheap_default",
        selected_model=domain.default_model,
    )
