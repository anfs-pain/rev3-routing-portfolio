"""Synthetic policies, with no vendor endpoints, API keys or private prompts."""
import re
from dataclasses import dataclass, field

@dataclass
class RoutingDomain:
    default_model: str
    never_downgrade: bool = False
    manual_suggest: str | None = None
    escalation_panel: str | None = None
    panel_members: list[str] = field(default_factory=list)

@dataclass
class RoutingConfig:
    domains: dict[str, RoutingDomain]

def classify_domain(text: str) -> str:
    words = set(re.findall(r"[a-z]+", text.lower()))
    if words & {"compliance", "policy"}:
        return "compliance"
    if words & {"analysis", "variance", "statistics"}:
        return "analysis"
    return "general_fallback"

def demo_config() -> RoutingConfig:
    return RoutingConfig({
        "general_fallback": RoutingDomain("mock-fast"),
        "analysis": RoutingDomain("mock-fast", manual_suggest="Request human review",
                                  escalation_panel="demo-panel", panel_members=["mock-review","mock-fast"]),
        "compliance": RoutingDomain("mock-review", never_downgrade=True),
    })
