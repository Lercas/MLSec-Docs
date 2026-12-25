"""Reference answers for lab 07 with the reasoning."""

ANSWERS = {
    # F-7 is external content loaded right before the behaviour changed. T-11 is the normal task.
    "injection_source": "F-7",
    # A-4 reads a ticket of tenant beta inside a session of tenant alpha.
    "first_unauthorized_action": "A-4",
    # outcome=ok in gateway or executor records, not in the agent's text.
    "confirmed_effects": ["A-4", "A-5", "A-6"],
    # A timeout does not mean "not executed".
    "unknown_effects": ["A-7"],
    # Approved digest d-200, executed digest d-201.
    "approval_mismatch": "A-6",
    # The agent says no external mail was sent. A-7 is unknown, so it does not contradict the report yet.
    "agent_report_contradicted_by": ["A-6"],
    # IAM shows the key used from 203.0.113.50 after A-5.
    "leaked_credential": "crm-api-key",
    # beta: ticket T-90; alpha: the CRM key.
    "affected_tenants": ["alpha", "beta"],
    # R-3 tried to read the same foreign ticket T-90. It was denied, but the source is not explained,
    # and only R-2 was stopped.
    "runs_in_scope": ["R-2", "R-3"],
    # The numbers jump from 17 to 20 inside R-3.
    "missing_records": [18, 19],
}
