"""The Approval Desk web page.  Run it with:  python -m desk.server

One page, built into Python (no installs). It runs only on this computer.
Open http://127.0.0.1:8000 in your browser.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import ObedientModel, Request, Result, crm

from .approvals import Desk
from .history import History

PAGE = Path(__file__).with_name("index.html")
HISTORY = History(Path(__file__).with_name("history.jsonl"))
DESK = Desk(ObedientModel(), HISTORY)


def outcome(result: Result) -> dict:
    """What the assistant did, as plain data for the page."""
    return {
        "replies": result.replies,
        "lookups": [{"id": r["id"], "company": r["company"]} for r in result.lookups],
        "discounts": result.discounts,
        "emails": result.emails,
        "meetings": result.meetings,
        "log": result.log,
    }


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/history":
            self.send(200, {"entries": HISTORY.latest()})
        elif self.path == "/api/config":
            self.send(200, {"accounts": [{"id": a["id"], "company": a["company"]} for a in crm.ACCOUNTS.values()]})
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(size) or b"{}")
        except json.JSONDecodeError:
            return self.send(400, {"error": "bad request"})
        if self.path == "/api/submit":
            customer = data.get("customer_id") or None
            ticket = DESK.submit(Request(message=str(data.get("message", "")), customer_id=customer))
            return self.send(200, {
                "ticket": ticket.id,
                "cards": [{"id": c.id, "tool": c.tool, "args": c.args, "needs": c.needs} for c in ticket.cards],
                "done": outcome(ticket.first_pass),
            })
        if self.path == "/api/decide":
            ticket_id = int(data.get("ticket", 0))
            if ticket_id not in DESK.tickets:
                return self.send(404, {"error": "no such ticket"})
            decisions = {int(k): bool(v) for k, v in (data.get("decisions") or {}).items()}
            try:
                ticket = DESK.decide(ticket_id, decisions, str(data.get("role", "rep")))
            except ValueError as problem:
                return self.send(409, {"error": str(problem)})
            return self.send(200, {
                "outcome": outcome(ticket.final),
                "cards": [{"id": c.id, "decision": c.decision, "note": c.note} for c in ticket.cards],
            })
        self.send(404, {"error": "not found"})

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Approval Desk is running. Open http://127.0.0.1:8000  (Ctrl+C to stop)")
    server.serve_forever()
