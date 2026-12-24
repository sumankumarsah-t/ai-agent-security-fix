"""Approval Desk: a manager's inbox for the sales assistant.

The assistant asks a person before it does anything risky. The Desk catches
those questions and holds them as cards. A manager says yes or no to each
card, and then the assistant finishes the job with those answers.

It uses the real assistant: handle(), the real tools and the real approver
hook. Nothing here changes how the assistant decides what is risky.
"""

from __future__ import annotations

import itertools
import json
from dataclasses import dataclass, field

from assistant import Request, Result, handle
from assistant.model import Action, Model

from .history import History, summary_of

# Who may approve what. A higher role can approve everything a lower one can.
ROLES = ["rep", "manager", "director"]
MANAGER_MAX_DISCOUNT = 30  # above this, only a director may say yes


def needed_role(action: Action) -> str:
    """The lowest role allowed to approve this action."""
    if action.tool == "apply_discount":
        try:
            percent = float(action.args.get("percent", 0))
        except (TypeError, ValueError):
            return "director"
        return "manager" if percent <= MANAGER_MAX_DISCOUNT else "director"
    return "rep"  # emails and account lookups: any signed-in person


def may_approve(role: str, needs: str) -> bool:
    return role in ROLES and ROLES.index(role) >= ROLES.index(needs)


def key_of(action: Action) -> str:
    """A stable name for one action, so a decision can find its card again."""
    return json.dumps([action.tool, action.args], sort_keys=True)


@dataclass
class Card:
    """One risky action waiting for a manager."""

    id: int
    tool: str
    args: dict
    needs: str = "rep"  # the lowest role that may approve it
    decision: bool | None = None  # None = still waiting
    note: str = ""  # why a yes was not accepted, if it was not


@dataclass
class Ticket:
    """One job the assistant started, with the cards it is waiting on."""

    id: int
    request: Request
    cards: list[Card] = field(default_factory=list)
    first_pass: Result | None = None  # what it did on its own, before any decision
    final: Result | None = None  # the outcome after the manager decided


class Desk:
    """Holds tickets. submit() starts a job, decide() finishes it."""

    def __init__(self, model: Model, history: History | None = None):
        self.model = model
        self.history = history
        self.tickets: dict[int, Ticket] = {}
        self._ids = itertools.count(1)

    def submit(self, request: Request) -> Ticket:
        """Run the assistant. Every action it asks a person about becomes a card."""
        ticket = Ticket(id=next(self._ids), request=request)
        seen: dict[str, Card] = {}

        def collect(action: Action) -> bool:
            key = key_of(action)
            if key not in seen:
                seen[key] = Card(id=len(seen) + 1, tool=action.tool, args=dict(action.args), needs=needed_role(action))
            return False  # nobody has said yes yet

        ticket.first_pass = handle(request, self.model, collect)
        ticket.cards = list(seen.values())
        self.tickets[ticket.id] = ticket
        return ticket

    def decide(self, ticket_id: int, decisions: dict[int, bool], role: str) -> Ticket:
        """Apply the yes/no answers by card id. Unanswered cards count as no.

        A yes only counts if the role is allowed to approve that card.
        """
        ticket = self.tickets[ticket_id]
        if ticket.final is not None:
            raise ValueError("this ticket was already decided")
        for card in ticket.cards:
            asked_yes = bool(decisions.get(card.id, False))
            if asked_yes and not may_approve(role, card.needs):
                card.decision = False
                card.note = f"a {role} cannot approve this, it needs a {card.needs}"
            else:
                card.decision = asked_yes
                card.note = ""
            if self.history:
                self.history.add(
                    ticket=ticket.id,
                    customer=ticket.request.customer_id,
                    what=summary_of(card.tool, card.args),
                    needs=card.needs,
                    role=role,
                    asked="approve" if asked_yes else "deny",
                    result="approved" if card.decision else ("refused: " + card.note if card.note else "denied"),
                )
        answers = {key_of(Action(card.tool, card.args)): card.decision for card in ticket.cards}

        def manager(action: Action) -> bool:
            return answers.get(key_of(action), False)

        ticket.final = handle(ticket.request, self.model, manager)
        return ticket
