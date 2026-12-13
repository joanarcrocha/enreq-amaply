"""US3: request body of an offer. Prices reuse US1's Price type (EUR, 2 decimals)."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from .catalogue_models import Price

# SRS FR-44: MB Way and bank transfer are Must; cash "is not used" (S2-C1).
# PayPal and Apple Pay are Could and are left out of Sprint 1.
PaymentMethod = Literal["mbway", "transfer"]


class OfferItemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: str
    product_version: int = Field(ge=1)  # version the producer saw; a newer one means the selection is stale
    unit_price: Price | None = None  # agreed offer price; defaults to the catalogue reference price
    delivery_dates: list[date] = Field(min_length=1)


class OfferIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    period_id: str
    collection_point: Annotated[str, StringConstraints(min_length=1, max_length=120)]
    items: list[OfferItemIn] = Field(min_length=1, max_length=100)
    payment_methods: list[PaymentMethod] = Field(min_length=1)
    installment_options: list[int] = Field(min_length=1)
    publish: bool = True  # False keeps it as a draft that co-producers do not see

    @model_validator(mode="after")
    def check(self) -> "OfferIn":
        if len(set(self.payment_methods)) != len(self.payment_methods):
            raise ValueError("duplicate payment method")
        if len(set(self.installment_options)) != len(self.installment_options):
            raise ValueError("duplicate instalment option")
        if any(n < 1 or n > 12 for n in self.installment_options):
            raise ValueError("instalments must be between 1 and 12")
        self.installment_options.sort()
        return self
