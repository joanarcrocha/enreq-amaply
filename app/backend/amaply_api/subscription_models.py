"""US4: request models of a co-producer subscription. Quantities are decimal strings."""
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import Field, StringConstraints

from .catalogue_models import StrictModel
from .delivery_models import Identifier

PositiveQuantity = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=3)]


class DeliveryChoice(StrictModel):
    delivery_date: date
    quantity: PositiveQuantity


class LineIn(StrictModel):
    product_id: Identifier
    deliveries: list[DeliveryChoice] = Field(min_length=1, max_length=100)


class PaymentChoice(StrictModel):
    method: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
    installments: int = Field(default=1, ge=1, le=36)


class SubscriptionIn(StrictModel):
    offer_id: Identifier
    lines: list[LineIn] = Field(min_length=1, max_length=100)
    payment: PaymentChoice
