"""Interactive customer refund checker for Chai Corner Café.

Implements the rules in ``Cafe refund SOP.pdf``. Run with ``python refund.py``.
"""

from decimal import Decimal, InvalidOperation

MAX_REFUND_DAYS = 7
MANAGER_APPROVAL_THRESHOLD = Decimal("500")


def ask_days_since_purchase() -> int:
    """Prompt for a non-negative whole number of days since purchase."""
    while True:
        raw = input("How many days ago was the purchase? ").strip()
        try:
            days = int(raw)
        except ValueError:
            print("Please enter a whole number of days (e.g. 3).")
            continue
        if days < 0:
            print("Please enter 0 or a positive number of days.")
            continue
        return days


def ask_yes_no(question: str) -> bool:
    """Prompt for a yes/no answer and return True for yes, False for no."""
    while True:
        raw = input(f"{question} (yes/no): ").strip().lower()
        if raw in ("yes", "y"):
            return True
        if raw in ("no", "n"):
            return False
        print("Please answer 'yes' or 'no'.")


def ask_amount() -> Decimal:
    """Prompt for a positive refund amount in INR using Decimal."""
    while True:
        raw = input("Refund amount (INR): ").strip().lstrip("₹").strip()
        try:
            amount = Decimal(raw)
        except InvalidOperation:
            print("Please enter a valid amount (e.g. 250 or 500.50).")
            continue
        if not amount.is_finite() or amount <= 0:
            print("Please enter a positive amount.")
            continue
        return amount


def ask_payment_method() -> str:
    """Prompt for the customer's original payment method (cash or UPI)."""
    aliases = {"cash": "cash", "upi": "UPI"}
    while True:
        raw = input("How did the customer pay? (cash/UPI): ").strip().lower()
        if raw in aliases:
            return aliases[raw]
        print("Please answer 'cash' or 'UPI'.")


def evaluate_refund(
    days_since_purchase: int,
    bill_present: bool,
    is_opened: bool,
    amount: Decimal,
) -> tuple[str, list[str]]:
    """Apply the SOP rules in order and return (decision, reasons)."""
    reasons: list[str] = []
    if days_since_purchase > MAX_REFUND_DAYS:
        reasons.append(
            f"Purchase was {days_since_purchase} days ago; "
            f"refunds are only allowed within {MAX_REFUND_DAYS} days."
        )
    if not bill_present:
        reasons.append("Customer must show the bill.")
    if is_opened:
        reasons.append("Opened food or drink cannot be refunded.")

    if reasons:
        return "Reject", reasons
    if amount > MANAGER_APPROVAL_THRESHOLD:
        return (
            "Ask manager",
            [f"Refund of ₹{amount} is above ₹{MANAGER_APPROVAL_THRESHOLD}; manager approval required."],
        )
    return "Approve", [f"Refund of ₹{amount} approved."]


def main() -> None:
    """Ask all SOP questions one by one, then print the decision and payout."""
    print("Chai Corner Café — Customer Refund Check")
    try:
        days = ask_days_since_purchase()
        bill_present = ask_yes_no("Did the customer show the bill?")
        is_opened = ask_yes_no("Was the food or drink opened?")
        amount = ask_amount()

        decision, reasons = evaluate_refund(days, bill_present, is_opened, amount)
        payout = "-" if decision == "Reject" else ask_payment_method()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return

    print()
    print(f"Decision: {decision}")
    print(f"Reason: {' '.join(reasons)}")
    print(f"Payout: {payout}")


if __name__ == "__main__":
    main()
