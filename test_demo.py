import unittest
from routing_config import demo_config, classify_domain
from routing_engine import route_message, format_decision_log

class RouterTests(unittest.TestCase):
    def test_default(self):
        d = route_message("hello", demo_config())
        self.assertEqual((d.branch, d.selected_model), ("cheap_default", "mock-fast"))

    def test_escalation_manual_only(self):
        d = route_message("explain variance", demo_config(), force_escalate=True)
        self.assertEqual(d.branch, "budget_panel")
        self.assertGreater(d.panel_cost_estimate, 0)
        self.assertEqual(d.manual_suggestion, "Request human review")
        self.assertFalse(d.suggestion_auto_taken)
        self.assertIn("panel=demo-panel", format_decision_log(d))

    def test_protected(self):
        d = route_message("policy review", demo_config(), force_escalate=True)
        self.assertEqual(d.branch, "never_downgrade_hold")
        self.assertTrue(d.never_downgrade_respected)

    def test_fallback(self):
        d = route_message("policy review", demo_config(), force_fail=True)
        self.assertTrue(d.fail_cheap)
        self.assertEqual(d.selected_model, "mock-fast")

    def test_whole_words(self):
        self.assertEqual(classify_domain("informal policymaker"), "general_fallback")
