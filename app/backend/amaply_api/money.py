"""Money helpers shared by US4 (subscription totals) and US5 (settlement).

Money is Decimal, rounded half-up to cents once per delivery line; JSON carries decimal strings.
"""
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def money(value) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def fmt(value: Decimal) -> str:
    return str(money(value))


def line_amount(quantity, unit_price) -> Decimal:
    return money(Decimal(str(quantity)) * Decimal(str(unit_price)))
