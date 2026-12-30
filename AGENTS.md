# AGENTS.md — Chai Corner Café Customer Refunds

This repository is a **Python 3** project that implements the customer refund decision
process for **Chai Corner Café**, as defined in `Cafe refund SOP.pdf` (in the repo root).

## Source of truth

`Cafe refund SOP.pdf` is the authoritative specification. Read it before changing any
decision logic. Do not edit or delete the PDF. If code and the SOP disagree, the SOP
wins: update the code, and note the correction here.

## Business rules (from the SOP)

Evaluate refund eligibility in this exact order:

1. **Time limit:** A refund is allowed only within **7 days of purchase**
   (`days_since_purchase <= 7`; day 7 is allowed, day 8 is not).
2. **Proof of purchase:** The customer **must show the bill**.
3. **Condition:** Food or drink that has been **opened gets no refund**.

### Decision precedence

| Condition | Decision |
| --- | --- |
| Any of rules 1–3 fails | `Reject` |
| Rules 1–3 all pass **and** amount is **above ₹500** (`amount > 500`) | `Ask manager` |
| Rules 1–3 all pass **and** amount is **≤ ₹500** | `Approve` |

- A manager is **never** asked when a rule 1–3 check has already failed: rejection takes
  precedence over escalation.
- Exactly **₹500** is approved without manager approval; escalation starts at ₹500.01.
- **Payout:** Refunds are paid back **the same way the customer paid** (cash or UPI).
  Payment method does not affect the approve / reject / escalate decision, and no
  alternative payout method may be substituted.

## Project layout and behavior

- Keep the project to a **single file, `refund.py`**, at the repository root, runnable
  with `python refund.py`. No external dependencies, packages, config files, test
  directories, or virtual environments — Python's standard library only.
- The program asks the SOP questions **one by one**, collecting **all four rule inputs**
  before deciding (do not short-circuit the questionnaire on an early failure):
  1. Days since purchase — non-negative integer.
  2. Bill shown — yes/no.
  3. Food or drink opened — yes/no.
  4. Refund amount in INR — positive `decimal.Decimal` value (never `float`).
- Re-prompt on invalid answers instead of crashing or silently accepting them. Handle
  `EOFError` and `KeyboardInterrupt` cleanly.
- After evaluating the four inputs, ask for the original payment method (**cash** or
  **UPI**) **only if the decision is not `Reject`**, and use that method as the payout.
- Print the decision (`Reject`, `Ask manager`, or `Approve`), the reason(s), and the
  payout method (`-` on rejection).
- Define `MAX_REFUND_DAYS = 7` and `MANAGER_APPROVAL_THRESHOLD = Decimal("500")` as named
  constants — do not scatter magic numbers through the code. Keep the SOP rules in a
  pure evaluation function separate from the `input()` prompting, with type hints and
  concise docstrings.
- Never invent extra refund rules (e.g. receipts by email, store credit, partial
  refunds, or extra approval tiers) that are not in the SOP.

## Verification checklist

Run the program and check these scenarios with `python refund.py`:

- day 0, day 7 (approve), day 8 (reject)
- bill shown vs. not shown
- sealed vs. opened item
- ₹500 (approve), ₹500.01 / ₹501 (ask manager)
- rule failure combined with amount > ₹500 → `Reject` (precedence)
- cash and UPI payout methods returning the original method when not rejected
- invalid inputs (negative days, non-numeric amount, answers other than yes/no or
  cash/UPI) produce a re-prompt rather than a crash
