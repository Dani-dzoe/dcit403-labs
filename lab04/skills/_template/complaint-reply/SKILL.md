---
name: complaint-reply
description: Drafts polite, policy-compliant replies to NetLink Ghana customer complaints. Use when a customer message has been classified and needs a formal response.
---

# Complaint Reply

## Scope
Drafts customer-facing email or WhatsApp replies for NetLink Ghana across billing, network, account, and general enquiries.

## Inputs
- Customer complaint text (may contain English, Ghanaian Pidgin, or multiple issues)
- Classified `category` (`billing`, `network`, `account`, or `other`)
- Detected `sentiment` (`positive`, `neutral`, `negative`, or `angry`)
- Assigned `team` and `next_steps`
- Company policy (`references/policy.md`) and tone example (`examples/good_reply.md`)

## Steps
1. Check if the message is actually praise/positive feedback rather than a complaint; if so, thank the customer warmly without issuing an unnecessary apology.
2. Check if the message contains threats of legal action, lawsuits, or regulatory escalation; if so, apply the mandatory escalation rule immediately without admitting fault.
3. Address **every** distinct issue raised in the customer's message (do not ignore secondary questions).
4. Generate a unique ticket reference in the exact format `NL-2026-XXXX` (where `XXXX` is 4 digits).
5. State a clear next step with a concrete timeframe (e.g., within 24 hours or 3 working days) consistent with `references/policy.md`.

## Output format
- Plain, polite English (even if the customer wrote in Pidgin—never mimic Pidgin or sound defensive).
- Include:
  1. A sincere **apology** (unless the message is purely praise).
  2. A **ticket number** matching `NL-2026-XXXX`.
  3. A concrete **next step and timeframe**.

## Constraints
- Never blame the customer, even if their message is angry or insulting.
- Never promise cash refunds or compensation outside `references/policy.md`.
- Never admit legal liability on threats of legal action.

## Examples
See `examples/good_reply.md` for tone, structure, and ticket formatting.

## References
See `references/policy.md` for allowed bill credits, SLA timeframes, and escalation rules.
