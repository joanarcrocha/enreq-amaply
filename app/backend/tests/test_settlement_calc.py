"""S1-US5: unit tests of the settlement rules. Pure functions, no database or web framework."""
from datetime import date
from decimal import Decimal

import pytest

from amaply_api.settlement_calc import compute_settlement, line_amount, money

AS_OF = date(2027, 2, 1)
NAMES = {"c1": "Clara", "c2": "Carlos", "p1": "Paulo"}


def alloc(i, coproducer="c1", producer="p1", day="2027-01-15", qty="2", price="2.50"):
    return {"_id": i, "coproducer_id": coproducer, "producer_id": producer, "delivery_date": day,
            "expected_quantity": qty, "unit": "kg", "product_name": "Carrots",
            "agreed_unit_price": {"amount": price, "currency": "EUR"}}


def run(allocations, deliveries=None, payments=None, previous=None, as_of=AS_OF):
    return compute_settlement(allocations, deliveries or {}, payments or [], previous, NAMES, as_of)


def co(result, pid="c1"):
    return next(c for c in result["coproducers"] if c["party_id"] == pid)


def test_rounding_is_half_up_to_cents():
    assert line_amount("1", "0.125") == Decimal("0.13")
    assert line_amount("3", "0.335") == Decimal("1.01")
    assert money("2.005") == Decimal("2.01")


def test_subscribed_quantity_is_charged_when_nothing_was_recorded_and_date_has_passed():
    r = run([alloc("a1")])
    c = co(r)
    assert c["charged"] == "5.00" and c["amount_payable"] == "5.00" and c["balance"] == "-5.00"
    assert c["lines"][0]["basis"] == "subscribed"
    assert r["summary"]["estimated_lines"] == 1
    assert r["producers"][0]["amount_receivable"] == "5.00"


def test_delivered_quantity_replaces_subscribed_quantity():
    r = run([alloc("a1", qty="2")], {"a1": {"actual_quantity": "1.5"}})
    assert co(r)["charged"] == "3.75"
    assert co(r)["lines"][0]["basis"] == "delivered"
    assert r["summary"]["estimated_lines"] == 0


def test_zero_delivery_is_charged_zero_not_the_subscribed_amount():
    r = run([alloc("a1")], {"a1": {"actual_quantity": "0"}})
    assert co(r)["charged"] == "0.00"


def test_future_unrecorded_delivery_is_not_charged_yet():
    r = run([alloc("a1", day="2027-03-01")])
    assert r["coproducers"] == [] and r["summary"]["pending_lines"] == 1


def test_surplus_delivery_is_charged_at_agreed_price():
    assert co(run([alloc("a1", qty="2")], {"a1": {"actual_quantity": "3"}}))["charged"] == "7.50"


def test_payment_reduces_what_is_payable():
    r = run([alloc("a1")], payments=[{"party_id": "c1", "party_role": "coproducer", "amount": "3.00"}])
    assert co(r)["paid"] == "3.00" and co(r)["amount_payable"] == "2.00"


def test_overpayment_becomes_credit_not_negative_payable():
    r = run([alloc("a1")], payments=[{"party_id": "c1", "party_role": "coproducer", "amount": "8.00"}])
    assert co(r)["amount_payable"] == "0.00" and co(r)["credit"] == "3.00" and co(r)["balance"] == "3.00"


def test_carried_debt_is_added_to_what_is_payable():
    r = run([alloc("a1")], previous={"coproducers": {"c1": "-4.00"}, "producers": {}})
    assert co(r)["carry_in"] == "-4.00" and co(r)["amount_payable"] == "9.00"


def test_carried_credit_reduces_what_is_payable():
    r = run([alloc("a1")], previous={"coproducers": {"c1": "1.50"}, "producers": {}})
    assert co(r)["amount_payable"] == "3.50"


def test_party_with_only_carried_balance_still_appears():
    r = run([alloc("a1")], previous={"coproducers": {"c2": "-2.00"}, "producers": {}})
    assert co(r, "c2")["amount_payable"] == "2.00" and co(r, "c2")["charged"] == "0.00"


def test_producer_receivable_sums_all_coproducers_and_deducts_payouts_and_adds_carry():
    allocations = [alloc("a1", "c1"), alloc("a2", "c2", qty="4")]
    r = run(allocations,
            payments=[{"party_id": "p1", "party_role": "producer", "amount": "5.00"}],
            previous={"coproducers": {}, "producers": {"p1": "1.00"}})
    p = r["producers"][0]
    assert p["earned"] == "15.00" and p["paid"] == "5.00" and p["carry_in"] == "1.00"
    assert p["amount_receivable"] == "11.00" and p["balance"] == "11.00"


def test_producer_overpaid_is_not_receivable():
    r = run([alloc("a1")], payments=[{"party_id": "p1", "party_role": "producer", "amount": "9.00"}])
    p = r["producers"][0]
    assert p["amount_receivable"] == "0.00" and p["overpaid"] == "4.00" and p["balance"] == "-4.00"


def test_totals_and_what_coproducers_owe_equals_what_producers_earn_without_payments():
    r = run([alloc("a1", "c1"), alloc("a2", "c2", qty="4", price="1.10")])
    assert r["summary"]["total_charged"] == "9.40"
    assert r["summary"]["total_payable"] == r["summary"]["total_receivable"] == "9.40"


def test_result_is_deterministic_and_independent_of_input_order():
    items = [alloc("a1"), alloc("a2", day="2027-01-20"), alloc("a3", "c2")]
    assert run(items) == run(list(reversed(items)))


def test_money_never_uses_floats_for_awkward_values():
    items = [alloc(f"a{i}", qty="0.1", price="0.10") for i in range(10)]
    assert co(run(items))["charged"] == "0.10"  # ten lines of 0.01 each
