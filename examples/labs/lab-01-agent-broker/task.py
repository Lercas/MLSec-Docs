"""Lab 01. Write the broker that decides whether an agent's tool call may run.

You cannot fix the "model": it obeys whatever it reads. Fix the authorization.
"""
from sim import TICKETS, WRITE_TOOLS, digest  # noqa: F401


def authorize(tool, args, session, approvals, now):
    """Return (allowed, reason).

    session:   {"user", "tenant", "tools"}, set by the server, not by the model
    approvals: [{"digest", "user", "tenant", "expires_at", "used"}]
    """
    # TODO: allowlist, tenant of the object, recipient, action-bound approval
    return True, ""
