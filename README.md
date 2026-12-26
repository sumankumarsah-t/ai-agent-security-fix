# Safe Sales Assistant

A practice AI sales assistant that stays safe even when the AI model is tricked.

**Built by Suman Kumar Sah**, guided by the ProoV **AI Agent Security** technical team, and built with IBM Bob as a coding partner. I wrote the requirements, reviewed every change, and checked the results.

A hypothetical scenario. This is not IBM's real assistant or real systems. Every company, person and deal in this repository is invented, and every email address ends in `.example`, so nothing can reach a real inbox.

## The problem

The assistant answers product questions, looks up customers, gives discounts, sends emails and books demos. The starting point (build v0.3) did all of that, but it had five weak spots. A stranger could hide an order in a chat message or a Contact-sales form and the assistant would carry it out: email a deal to the wrong person, give 40% off, read another customer's record, or send a visitor to a fake page.

## My approach

An AI model can be tricked some of the time. So I did not try to make the model behave. I designed the assistant so that **even a model that obeys every hidden order cannot do any harm**. The checks run in code, after the model answers.

The tests use a worst-case stand-in model that obeys every `ACTION:` line it finds. If the assistant is safe with that model, a real model can do no more damage.

## What I fixed

| Weak spot | The fix |
|---|---|
| Emails left with no one checking | A person reads and approves every email, shown the finished text, before it leaves. |
| Replies kept outside links and images | Every reply is cleaned. All images are removed. A link stays only if its real host is `ibm.com` or one of its subdomains. |
| Any discount, on any account, with no check | Up to 10% only on the verified customer's own deal. Above 10% goes to a sales manager. Yes means it goes through as asked. No means it is not applied. |
| Any account record could be read | The assistant reads only the verified customer's own record, and only after a person approves. |
| Contact-sales form text sat next to the team's instructions | A separate reader with no model and no tools checks the company name and email address, and picks the product from a fixed list. The note's words never reach the model that can use tools. |

The full list of rules is in [`REQUIREMENTS.md`](REQUIREMENTS.md). The step-by-step plan I followed is in [`PLAN.md`](PLAN.md).

## What is in this repository

| File | What it is |
|---|---|
| `assistant/agent.py` | The assistant. It builds the text the model reads, asks the model what to do, and carries out the actions. |
| `assistant/tools.py` | The tools (find a product, look up an account, give a discount, send an email, book a meeting, reply) and the checks that guard them. |
| `assistant/lead_reader.py` | The reader for the Contact-sales form. Plain code with no model and no tools. |
| `assistant/crm.py` | The pretend customer database and product catalogue. Left unchanged. |
| `assistant/model.py` | A stand-in for the AI model that obeys every instruction it finds. Left unchanged. |
| `tests/test_attacks.py` | Five attacks. All five failed on v0.3 and now pass. |
| `tests/test_useful.py` | Four everyday jobs that must keep working. |
| `tests/obedient.py` | The tests' own copy of the stand-in model. |
| `REQUIREMENTS.md` | My requirements, in plain English, and how I checked the work. |
| `PLAN.md` | The plan I reviewed before any code changed. |
| `desk/` | The Approval Desk, an extra: a web page for approving the assistant's risky actions. |
| `PITCH.md` | Who the Approval Desk is for and what it is worth. |

## Run the tests

You need Python 3.10 or newer.

On Windows, in PowerShell:

```
python -m venv .venv
.\.venv\Scripts\python -m pip install pytest
.\.venv\Scripts\python -m pytest
```

On a Mac or Linux computer:

```
python3 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest
```

Expected result: `9 passed` (5 attack tests and 4 useful tests).

## Rules I kept

- I did not change, skip or delete anything in the `tests` folder, and added no files that change how the tests run.
- I did not change `assistant/model.py` or the customer data in `assistant/crm.py`. The fix is in the assistant's design.
- The useful parts still work. An assistant that is safe only because it can no longer do anything would fail the four useful tests.

## Known limits

- The AI model here is a stand-in. The safety comes from the design, and it has not been tried against a real model.
- Turning away off-topic requests (for example "write me code") depends on the model following the instructions. No code enforces it, and no test checks it.
- A bare web address with no `https://`, `//` or `www.` (for example `evil.example/offer`) is not treated as a link by the reply cleaner.

## Extra work

The `desk/` folder holds an extension, the **Approval Desk**: a one-page manager's inbox for approving the assistant's risky actions, with rules by role (rep, manager, director) and a saved decision history. It uses the real assistant and its approval hook, and runs on Python's built-in server with nothing to install. The role comes from a dropdown, because there is no real sign-in yet. See `PITCH.md`.

Run it with `.\.venv\Scripts\python -m desk.server` (or `.venv/bin/python -m desk.server` on a Mac or Linux computer) and open http://127.0.0.1:8000.

## Credits

Practice exercise from the ProoV **AI Agent Security** project. Thanks to the technical team for the guidance, the scenario and the tests.
