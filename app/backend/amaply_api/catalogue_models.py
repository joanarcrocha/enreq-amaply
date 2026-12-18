"""US1: prices and quantities serialize as decimal strings."""
from decimal import Decimal
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Unit = Literal["kg", "g", "l", "ml", "unit", "basket"]

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Price(StrictModel):
    amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    currency: Literal["EUR"] = "EUR"

class Component(StrictModel):
    product_id: str
    quantity: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=3)
    quantity_min: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=3)
    quantity_max: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=3)
    unit: Unit

    @model_validator(mode="after")
    def quantity_range(self):
        if (self.quantity_min is None) != (self.quantity_max is None):
            raise ValueError("both_range_bounds_required")
        if self.quantity_min is not None:
            if self.quantity is not None:
                raise ValueError("exact_quantity_or_range")
            if self.quantity_min > self.quantity_max:
                raise ValueError("range_min_exceeds_max")
        return self

class ProductIn(StrictModel):
    kind: Literal["simple", "composite"]
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]
    image_path: str
    delivery_unit: Unit
    reference_price: Price
    components: list[Component] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def composition(self):
        if self.kind == "simple" and self.components:
            raise ValueError("simple_components")
        ids = [c.product_id for c in self.components]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate_components")
        return self

class ProductOut(ProductIn):
    id: str
    producer_id: str
    amap_id: str
    version: int
    created_at: str
    updated_at: str

class ProductList(BaseModel):
    items: list[ProductOut]
