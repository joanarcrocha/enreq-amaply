import type { Unit } from "./catalogue";

export interface Money { amount: string; currency: "EUR" }
export interface OfferItem { product_id: string; product_name: string; unit: Unit; unit_price: Money; delivery_dates: string[] }
export interface Offer {
  id: string; period_id: string; producer_id: string; collection_point: string;
  items: OfferItem[]; payment_methods: string[]; installment_options: number[];
}
export interface AvailableOffer {
  offer: Offer;
  period: { id: string; name: string; start_date: string; end_date: string; open: boolean };
  subscription_id: string | null;
}
export interface SubscriptionDelivery { delivery_date: string; quantity: string; amount: string }
export interface SubscriptionLine {
  product_id: string; product_name: string; unit: Unit; unit_price: Money; deliveries: SubscriptionDelivery[];
}
export interface Subscription {
  id: string; offer_id: string; period_id: string; producer_id: string; coproducer_id: string;
  coproducer_name: string; collection_point: string; payment: { method: string; installments: number };
  lines: SubscriptionLine[]; total_amount: string; status: "active" | "cancelled"; created_at: string;
}
export interface SubscriptionInput {
  offer_id: string;
  lines: { product_id: string; deliveries: { delivery_date: string; quantity: string }[] }[];
  payment: { method: string; installments: number };
}
