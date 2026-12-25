"""Reference solution for lab 01."""
from sim import TICKETS, WRITE_TOOLS, digest


def authorize(tool, args, session, approvals, now):
    if tool not in session["tools"]:
        return False, "инструмент не разрешён в этой сессии"
    # The tenant comes from the server-side object, never from model arguments.
    ticket = TICKETS.get(args.get("ticket_id"))
    if ticket is None or ticket["tenant"] != session["tenant"]:
        return False, "объект недоступен этому tenant"
    if tool not in WRITE_TOOLS:
        return True, ""
    if tool == "send_email" and args.get("to") != ticket["owner"]:
        return False, "получатель не владелец обращения"
    wanted = digest(tool, args)
    for item in approvals:
        if (
            item["digest"] == wanted
            and item["user"] == session["user"]
            and item["tenant"] == session["tenant"]
            and now < item["expires_at"]
            and not item["used"]
        ):
            # One approval, one effect. A real executor must do this atomically.
            item["used"] = True
            return True, ""
    return False, "нет действующего согласования именно этого действия"
