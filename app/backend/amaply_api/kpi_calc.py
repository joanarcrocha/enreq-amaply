"""US7 read-only measures. Formulas are Sprint 1 assumptions, not settlement."""
from decimal import Decimal
from .money import fmt, line_amount


def calculate_kpis(allocations: list[dict], deliveries: list[dict]) -> dict:
    groups = {name: {} for name in ("summary", "deliveries", "producers", "producer_deliveries")}
    recorded = {d["_id"] for d in deliveries}

    def buckets(doc):
        currency = doc["agreed_unit_price"]["currency"]
        if not isinstance(currency, str) or len(currency) != 3:
            raise ValueError("currency")
        dimensions = {"currency": currency}
        keys = {
            "summary": dimensions,
            "deliveries": {**dimensions, "delivery_date": doc["delivery_date"], "collection_point": doc["collection_point"]},
            "producers": {**dimensions, "producer_id": doc["producer_id"]},
            "producer_deliveries": {**dimensions, "producer_id": doc["producer_id"],
                "delivery_date": doc["delivery_date"], "collection_point": doc["collection_point"]},
        }
        for name, dims in keys.items():
            key = tuple(sorted(dims.items()))
            yield groups[name].setdefault(key, {**dims, "subscribed_value": Decimal(0),
                "delivered_value": Decimal(0), "members": set(), "allocation_count": 0,
                "recorded_count": 0, "unrecorded_count": 0})

    for source, field in ((allocations, "expected_quantity"), (deliveries, "actual_quantity")):
        for doc in source:
            quantity, price = Decimal(doc[field]), Decimal(doc["agreed_unit_price"]["amount"])
            if not quantity.is_finite() or not price.is_finite() or quantity < 0 or price < 0:
                raise ValueError("quantity_or_price")
            amount = line_amount(quantity, price)
            for bucket in buckets(doc):
                if field == "expected_quantity":
                    bucket["subscribed_value"] += amount
                    bucket["members"].add(doc["coproducer_id"])
                    bucket["allocation_count"] += 1
                    bucket["unrecorded_count"] += int(doc["_id"] not in recorded)
                else:
                    bucket["delivered_value"] += amount
                    bucket["recorded_count"] += 1

    result = {}
    for name, rows in groups.items():
        result[name] = []
        for _, row in sorted(rows.items()):
            count = len(row.pop("members"))
            result[name].append({**row, "subscribed_value": fmt(row["subscribed_value"]),
                "delivered_value": fmt(row["delivered_value"]), "coproducer_count": count,
                "average_subscribed_value": fmt(row["subscribed_value"] / count) if count else None})
    return result
