# Approval Desk

**The assistant can ask. Only a person can say yes.**

Approval Desk is a manager's inbox for an AI sales assistant. When the assistant wants to do something risky, such as send an email, give a big discount or read a customer record, it does not do it. The request lands in the inbox as a card with the exact final text. A person clicks Approve or Deny, and only then does the assistant finish the job.

## Who it is for

- **Sales teams** that want an AI assistant talking to website visitors, but cannot let it email customers or give away margin on its own.
- **Sales managers and deal desks** who already approve discounts above a limit and want to do it in one place.
- **Compliance and security teams** who must show that a human signed off on every email, every large discount and every record the assistant read.

## What it is worth to them

- **Protects margin.** Anything above the 10% limit waits for a sales manager. If the manager says yes, it goes through exactly as asked. If not, it is never applied.
- **Protects customer data.** The assistant reads only the verified customer's own record, and only after a person approves. Another customer's deal cannot be read, even if a visitor asks nicely.
- **Stops hidden orders.** Text pasted into the chat or typed into the Contact-sales form can hide instructions. The design does not rely on the AI refusing: even an AI that obeys every instruction cannot send an email, give a 40% discount or leak a deal without a person's yes.
- **Keeps the useful parts.** Product questions, demo booking and 10% offers on the customer's own deal still work with no human in the way.
- **Rules by role.** A rep can approve emails and lookups. A manager can approve discounts up to 30%. Only a director can approve more. A yes from someone without that right is refused, and the card says why.
- **A saved decision history.** Every decision is written to a file: when, who (which role), what, and the result, including refused yeses. Email bodies are not stored. A ticket cannot be decided twice.

## What is real and what is a stand-in

- The safety rules are real code in this repository, checked by nine tests (five attacks, four everyday jobs).
- The Desk runs the real assistant and the real approval hook.
- The AI model is a stand-in that obeys every `ACTION:` line it finds. That is the worst case on purpose. A real model would be tricked less often, never more.
- Customers, deals and addresses are invented. Every address ends in `.example`.
- The role is picked from a dropdown on the page, and there is no real sign-in yet. The server checks the role it is told, but a real product needs each person to log in so the role cannot be chosen freely. The history file is a plain log that is not yet protected against editing.

## Try it

```
python -m desk.server
```

Open http://127.0.0.1:8000, pick an attack, send it, and watch the inbox.
