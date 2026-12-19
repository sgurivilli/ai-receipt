import json
import unittest

from ai_receipt import RECORD, Gateway, log_is_intact, receipt

AGENT = "sched-01"


class GatewayTest(unittest.TestCase):
    def setUp(self):
        self.gw = Gateway()

    def ask_all(self):
        return {r: self.gw.request(AGENT, r, list(f)) for r, f in RECORD.items()}

    def test_only_allowed_fields_are_returned(self):
        got = self.ask_all()
        self.assertEqual(set(got["Appointment"]), {"start", "practitioner"})
        self.assertEqual(got["MedicationRequest"], {})
        self.assertEqual(got["Condition"], {})

    def test_patient_answer_is_enforced(self):
        self.gw.patient_says_no(AGENT, "Appointment.practitioner")
        self.assertEqual(set(self.ask_all()["Appointment"]), {"start"})
        self.assertIn("You told us not to share your doctor's name. We didn't.",
                      receipt(self.gw.log, self.gw.head, AGENT))

    def test_patient_answer_cannot_add_access(self):
        self.gw.patient_says_no(AGENT, "Condition.code")
        self.assertEqual(self.ask_all()["Condition"], {})

    def test_no_medical_values_in_log(self):
        self.ask_all()
        text = json.dumps(self.gw.log)
        for fields in RECORD.values():
            for value in fields.values():
                self.assertNotIn(value, text)

    def test_agent_text_never_reaches_log_or_receipt(self):
        self.gw.request(AGENT, "Condition", ["secret words"])
        self.gw.request(AGENT, "secret words", ["code"])
        self.assertNotIn("secret", json.dumps(self.gw.log))
        self.assertNotIn("secret", receipt(self.gw.log, self.gw.head, AGENT))

    def test_changed_logs_are_detected(self):
        self.ask_all()
        edited, shorter, reordered = self.gw.log, self.gw.log[:-1], self.gw.log[::-1]
        edited[1]["blocked"] = []
        self.assertTrue(log_is_intact(self.gw.log, self.gw.head))
        for bad in (edited, shorter, reordered, []):
            self.assertFalse(log_is_intact(bad, self.gw.head))
            with self.assertRaises(ValueError):
                receipt(bad, self.gw.head, AGENT)

    def test_callers_cannot_change_the_real_log(self):
        self.ask_all()
        self.gw.log.clear()
        self.assertEqual(len(self.gw.log), 3)

    def test_unknown_agents_and_fields_are_refused(self):
        with self.assertRaises(PermissionError):
            self.gw.request("nobody", "Appointment", ["start"])
        with self.assertRaises(PermissionError):
            self.gw.patient_says_no("nobody", "Appointment.start")
        with self.assertRaises(ValueError):
            self.gw.patient_says_no(AGENT, "Nope.nope")


if __name__ == "__main__":
    unittest.main()
