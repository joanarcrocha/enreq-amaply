"""US5: pure settlement calculation (no database, no framework), so it is easy to unit test.

Rules (Sprint 1 assumptions, to confirm with the client, see docs/sprint1/us4-us5-contract):
  * Money is Decimal, rounded half-up to cents once per delivery line.
  * A line is charged on the delivered quantity when a delivery was recorded (US6). A line
    without a record is charged on the subscribed quantity only if its delivery date has
    already passed (basis "subscribed", counted as estimated); a future delivery is not
    charged yet (counted as pending).
  * Co-producer balance = carry_in + paid - charged. Positive is credit, negative is debt;
    amount_payable = max(0, -balance).
  * Producer balance = carry_in + earned - paid_out. Positive is owed to the producer;
    amount_receivable = max(0, balance).
  * carry_in is the closing balance of the same party in the latest earlier settlement.
"""
from datetime import date
from decimal import Decimal

from .money import CENT, fmt, line_amount, money  # noqa: F401 (re-exported for the tests)


def compute_settlement(allocations: list[dict], deliveries: dict[str, dict], payments: list[dict],
                       previous: dict | None, names: dict[str, str], as_of: date) -> dict:
    """allocations: active subscription_allocations; deliveries: record by allocation id;
    payments: [{party_id, party_role, amount}]; previous: {"coproducers": {id: balance},
    "producers": {id: balance}} or None; names: user id -> display name."""
    previous = previous or {}
    prev_co = {k: Decimal(v) for k, v in previous.get("coproducers", {}).items()}
    prev_pr = {k: Decimal(v) for k, v in previous.get("producers", {}).items()}

    co: dict[str, dict] = {}
    pr: dict[str, Decimal] = {}
    estimated = pending = 0

    for a in sorted(allocations, key=lambda x: (x["delivery_date"], x["_id"])):
        record = deliveries.get(a["_id"])
        if record:
            quantity, basis = record["actual_quantity"], "delivered"
        elif date.fromisoformat(a["delivery_date"]) <= as_of:
            quantity, basis = a["expected_quantity"], "subscribed"
            estimated += 1
        else:
            pending += 1
            continue
        amount = line_amount(quantity, a["agreed_unit_price"]["amount"])
        entry = co.setdefault(a["coproducer_id"], {"charged": Decimal(0), "lines": []})
        entry["charged"] += amount
        entry["lines"].append({
            "allocation_id": a["_id"], "product_name": a["product_name"], "delivery_date": a["delivery_date"],
            "quantity": str(Decimal(str(quantity))), "unit": a["unit"],
            "unit_price": a["agreed_unit_price"]["amount"], "amount": fmt(amount), "basis": basis,
        })
        pr[a["producer_id"]] = pr.get(a["producer_id"], Decimal(0)) + amount

    paid_co: dict[str, Decimal] = {}
    paid_pr: dict[str, Decimal] = {}
    for p in payments:
        bucket = paid_co if p["party_role"] == "coproducer" else paid_pr
        bucket[p["party_id"]] = bucket.get(p["party_id"], Decimal(0)) + Decimal(p["amount"])

    coproducers = []
    for pid in set(co) | set(paid_co) | set(prev_co):
        charged = co.get(pid, {}).get("charged", Decimal(0))
        carry, paid = prev_co.get(pid, Decimal(0)), paid_co.get(pid, Decimal(0))
        balance = carry + paid - charged
        coproducers.append({
            "party_id": pid, "name": names.get(pid, pid), "carry_in": fmt(carry), "charged": fmt(charged),
            "paid": fmt(paid), "balance": fmt(balance), "amount_payable": fmt(max(Decimal(0), -balance)),
            "credit": fmt(max(Decimal(0), balance)), "lines": co.get(pid, {}).get("lines", []),
        })
    producers = []
    for pid in set(pr) | set(paid_pr) | set(prev_pr):
        earned = pr.get(pid, Decimal(0))
        carry, paid = prev_pr.get(pid, Decimal(0)), paid_pr.get(pid, Decimal(0))
        balance = carry + earned - paid
        producers.append({
            "party_id": pid, "name": names.get(pid, pid), "carry_in": fmt(carry), "earned": fmt(earned),
            "paid": fmt(paid), "balance": fmt(balance), "amount_receivable": fmt(max(Decimal(0), balance)),
            "overpaid": fmt(max(Decimal(0), -balance)),
        })
    coproducers.sort(key=lambda x: (x["name"], x["party_id"]))
    producers.sort(key=lambda x: (x["name"], x["party_id"]))

    return {
        "coproducers": coproducers, "producers": producers,
        "summary": {
            "total_charged": fmt(sum((Decimal(c["charged"]) for c in coproducers), Decimal(0))),
            "total_payable": fmt(sum((Decimal(c["amount_payable"]) for c in coproducers), Decimal(0))),
            "total_receivable": fmt(sum((Decimal(p["amount_receivable"]) for p in producers), Decimal(0))),
            "estimated_lines": estimated, "pending_lines": pending,
        },
    }
