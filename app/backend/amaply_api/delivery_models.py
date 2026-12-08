"""US4 -> US6 allocation contract; quantities never overwrite commitments."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator
from .catalogue_models import Price, StrictModel, Unit

Quantity = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=3)]
Identifier = Annotated[str, StringConstraints(min_length=1, max_length=120)]


class Allocation(StrictModel):
    id: Identifier
    amap_id: Identifier
    producer_id: Identifier
    coproducer_id: Identifier
    coproducer_name: Annotated[str, StringConstraints(min_length=1, max_length=120)]
    subscription_id: Identifier
    offer_id: Identifier
    period_id: Identifier
    product_id: Identifier
    product_name: Annotated[str, StringConstraints(min_length=1, max_length=120)]
    delivery_date: date
    collection_point: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    unit: Unit
    expected_quantity: Quantity
    agreed_unit_price: Price
    status: Literal["active", "cancelled"] = "active"


class Resolution(StrictModel):
    kind: Literal["replacement", "refund", "credit"]
    replacement_product_id: Identifier | None = None

    @model_validator(mode="after")
    def replacement(self):
        if (self.kind == "replacement") != (self.replacement_product_id is not None):
            raise ValueError("replacement_required_only_for_replacement")
        return self


class DeliveryIn(StrictModel):
    actual_quantity: Quantity
    resolution: Resolution | None = None
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""
