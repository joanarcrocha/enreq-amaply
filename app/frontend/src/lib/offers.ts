import type { Component, Unit } from "./catalogue";
import type { Money } from "./subscriptions";

export const PAYMENT_METHODS = ["mbway", "transfer"] as const; // SRS FR-44 (Must)
export const INSTALLMENT_CHOICES = [1, 2, 3, 4, 6, 12];

export interface Period { id: string; name: string; start_date: string; end_date: string; delivery_dates: string[] }

export interface ProducerOfferItem {
  product_id: string; product_name: string; unit: Unit; unit_price: Money; delivery_dates: string[];
  offer_type: "seasonal_basket" | "individual_product"; product_version: number; description: string;
  image_path: string; kind: "simple" | "composite"; components: (Component & { product_name: string | null })[];
  reference_price: Money;
}
export interface ProducerOffer {
  id: string; amap_id: string; producer_id: string; producer_name: string; period_id: string; period_name: string;
  status: "draft" | "published"; collection_point: string; items: ProducerOfferItem[];
  payment_methods: string[]; installment_options: number[]; created_at: string; published_at: string | null;
}
export interface OfferInput {
  period_id: string;
  collection_point: string;
  items: { product_id: string; product_version: number; unit_price: Money; delivery_dates: string[] }[];
  payment_methods: string[];
  installment_options: number[];
  publish: boolean;
}
