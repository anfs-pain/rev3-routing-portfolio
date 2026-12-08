"""CLI for decision records, not a model client."""
import argparse
import json
from dataclasses import asdict
from routing_config import demo_config
from routing_engine import route_message, format_decision_log

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    parser.add_argument("--escalate", action="store_true")
    parser.add_argument("--simulate-failure", action="store_true")
    args = parser.parse_args()
    decision = route_message(args.message, demo_config(), force_escalate=args.escalate,
                             force_fail=args.simulate_failure)
    decision.decision_log = format_decision_log(decision)
    print(json.dumps(asdict(decision), indent=2))
