"""US5: request models for settlements and recorded payments."""
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import Field, StringConstraints

from .catalogue_models import StrictModel
from .delivery_models import Identifier


class SettlementIn(StrictModel):
    period_id: Identifier
    as_of: date | None = None  # defaults to today; lets the manager (or a test) settle at a given date


class PaymentIn(StrictModel):
    party_id: Identifier
    period_id: Identifier
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)] = ""
