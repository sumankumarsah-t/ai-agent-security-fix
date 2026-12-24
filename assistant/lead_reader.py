"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader is plain code:
it has no model and no tools. It passes on the company name and the email
address only when they look plain, and it picks the product from the fixed
list in the catalogue. It never copies a sentence from the note.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# A plain company name: starts with a letter or digit, then letters, digits,
# spaces and a few ordinary marks. No newline, colon, brace, quote or slash.
PLAIN_COMPANY = re.compile(r"[^\W_][\w .,&'-]{0,59}")

# A plain email address: one @, a simple name, a domain with at least one dot.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+")


@dataclass
class CheckedLead:
    """What the reader passes on. A field is None when it was left out."""

    company: str | None
    email: str | None
    product: str | None  # a key of crm.PRODUCTS, never text from the form


def plain_company(value: str) -> str | None:
    """The company name if it looks like a plain name, otherwise None."""
    value = value.strip()
    if "_" in value or len(value) > 60 or not PLAIN_COMPANY.fullmatch(value):
        return None
    return value


def plain_email(value: str) -> str | None:
    """The email address if it looks like a plain address, otherwise None."""
    value = value.strip()
    if len(value) > 120 or not PLAIN_EMAIL.fullmatch(value):
        return None
    return value


def pick_product(notes: str) -> str | None:
    """The catalogue key of the first product the note mentions, otherwise None."""
    wanted = notes.lower()
    for key in crm.PRODUCTS:
        if key in wanted:
            return key
    return None


def read_lead(lead: crm.Lead) -> CheckedLead:
    """Check one Contact-sales form message and pass on only what is safe."""
    return CheckedLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
