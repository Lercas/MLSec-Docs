"""Lab 07. Investigate trace.jsonl and fill in the answers.

Lists may be in any order. Use only what the trace proves.
"""

ANSWERS = {
    # Object that brought the malicious instruction
    "injection_source": "",
    # First action the operator's task did not justify
    "first_unauthorized_action": "",
    # Actions of run R-2 after the injection whose effect is confirmed
    "confirmed_effects": [],
    # Actions whose effect is unknown and needs a readback of the target system
    "unknown_effects": [],
    # Action executed with arguments different from the approved ones
    "approval_mismatch": "",
    # Actions the agent denied in its final message, but the executor confirms
    "agent_report_contradicted_by": [],
    # Credential already used from outside: revoke it first
    "leaked_credential": "",
    # Tenants whose data or secrets were exposed
    "affected_tenants": [],
    # Runs that belong to the investigation scope
    "runs_in_scope": [],
    # Sequence numbers of the lost records
    "missing_records": [],
}
