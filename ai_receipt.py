"""AI receipt demo: a tiny need-to-know gateway for healthcare AI agents.

Copyright (c) 2026 Swaroop Gurivilli. All rights reserved.

All patient data here is made up. Run it:  python3 ai_receipt.py
Needs Python 3.9+ and nothing else. Tests:  python3 -m unittest
"""
import copy
import hashlib
import hmac
import json
from datetime import datetime, timezone

# 1. Fake FHIR-style data for one invented patient.
RECORD = {
    "Appointment": {"start": "2027-01-12T09:30", "practitioner": "Dr. Rivera",
                    "reason": "Diabetes follow-up"},
    "MedicationRequest": {"medication": "Metformin 500 mg"},
    "Condition": {"code": "Type 2 diabetes"},
}

# 2. The gateway, not the agent, decides each agent's purpose.
#    Otherwise an agent could simply claim a broader one.
AGENTS = {"sched-01": {"name": "Scheduling assistant", "purpose": "book_followup"}}

# 3. What each purpose may see. Anything not listed is blocked.
POLICY = {"book_followup": {"Appointment": ["start", "practitioner"]}}

# Plain-English words for the receipt. This is also the full list of real fields.
PURPOSE_WORDS = {"book_followup": "book your follow-up visit"}
FIELD_WORDS = {
    "Appointment.start": "your visit date and time",
    "Appointment.practitioner": "your doctor's name",
    "Appointment.reason": "the reason for your visit",
    "MedicationRequest.medication": "your medications",
    "Condition.code": "your diagnoses",
}
UNKNOWN = "unknown field"
START = "start"


def digest(entry):
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


class Gateway:
    def __init__(self):
        self._log = []
        self._head = START  # fingerprint of the newest entry, kept apart from the log
        self._patient_blocks = set()  # (purpose, "Resource.field")

    @property
    def log(self):
        """A copy, so callers can't change the gateway's own log."""
        return copy.deepcopy(self._log)

    @property
    def head(self):
        return self._head

    def patient_says_no(self, agent_id, field):
        """The patient answers a receipt. This can only remove access, never add it."""
        if agent_id not in AGENTS:
            raise PermissionError("Unknown agent")
        if field not in FIELD_WORDS:
            raise ValueError("Unknown field")
        self._patient_blocks.add((AGENTS[agent_id]["purpose"], field))

    def request(self, agent_id, resource, fields):
        """Return only permitted fields, and log what was shared and blocked."""
        if agent_id not in AGENTS:
            raise PermissionError("Unknown agent")
        purpose = AGENTS[agent_id]["purpose"]
        allowed = POLICY[purpose].get(resource, [])
        data, shared, blocked, refused = {}, [], [], []
        for field in dict.fromkeys(fields):
            name = f"{resource}.{field}"
            if name not in FIELD_WORDS:
                # Never copy an agent's own text into the log or the receipt.
                name = UNKNOWN
                blocked.append(name)
            elif (purpose, name) in self._patient_blocks:
                refused.append(name)
            elif field in allowed:
                data[field] = RECORD[resource][field]
                shared.append(name)
            else:
                blocked.append(name)
        entry = {
            "time": datetime.now(timezone.utc).isoformat(),
            "agent": agent_id,
            "purpose": purpose,
            # Field names only. Medical values never go in the log.
            "shared": shared,
            "blocked": blocked,
            "patient_blocked": refused,
            "prev": self._head,
        }
        entry["hash"] = digest(entry)
        self._log.append(entry)
        self._head = entry["hash"]
        return data


def log_is_intact(log, head):
    """Each entry holds the previous entry's hash, and the newest must match head.

    That catches edited, reordered, and deleted entries, including the last one.
    """
    prev = START
    for entry in log:
        if entry["prev"] != prev or not hmac.compare_digest(entry["hash"], digest(entry)):
            return False
        prev = entry["hash"]
    return hmac.compare_digest(prev, head)


def join(items):
    if len(items) < 2:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def receipt(log, head, agent_id, since=0):
    """Write the receipt from the gateway log, never from the AI's own account."""
    if not log_is_intact(log, head):
        raise ValueError("Log was changed. No receipt issued.")
    rows = [e for e in log[since:] if e["agent"] == agent_id]
    if not rows:
        return "No AI access recorded."

    def words(key):
        seen = dict.fromkeys(f for e in rows for f in e[key])
        return join([FIELD_WORDS.get(f, "something we didn't recognize") for f in seen])

    purpose = PURPOSE_WORDS[rows[0]["purpose"]]
    lines = [f"{AGENTS[agent_id]['name']} (AI) used your record to {purpose}.",
             f"It saw: {words('shared') or 'nothing'}."]
    if words("blocked"):
        lines.append(f"It also asked for {words('blocked')}. We blocked that.")
    if words("patient_blocked"):
        lines.append(f"You told us not to share {words('patient_blocked')}. We didn't.")
    return "\n".join(lines)


def main():
    gw = Gateway()
    # A scripted agent that asks for more than it needs.
    requests = [("Appointment", ["start", "practitioner", "reason"]),
                ("MedicationRequest", ["medication"]),
                ("Condition", ["code"])]
    print("WHAT THE AGENT GOT")
    for resource, fields in requests:
        print(f"  {resource}: {gw.request('sched-01', resource, fields)}")

    print("\nRECEIPT 1")
    print(receipt(gw.log, gw.head, "sched-01"))

    # The doctor's name can hint at a diagnosis, so the patient says no.
    print("\nPATIENT TAPS: don't share my doctor's name for booking")
    gw.patient_says_no("sched-01", "Appointment.practitioner")
    mark = len(gw.log)
    for resource, fields in requests:
        gw.request("sched-01", resource, fields)

    print("\nRECEIPT 2")
    print(receipt(gw.log, gw.head, "sched-01", since=mark))


if __name__ == "__main__":
    main()
