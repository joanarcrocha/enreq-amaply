import type { Unit } from "./catalogue";

export interface Allocation {
  id: string; amap_id: string; producer_id: string; coproducer_id: string;
  coproducer_name: string; subscription_id: string; offer_id: string; period_id: string;
  product_id: string; product_name: string; delivery_date: string;
  collection_point: string; unit: Unit; expected_quantity: string; status: "active" | "cancelled";
  agreed_unit_price: { amount: string; currency: "EUR" };
}
export interface Resolution { kind: "replacement" | "refund" | "credit"; replacement_product_id: string | null }
export interface DeliveryInput { actual_quantity: string; resolution: Resolution | null; note: string }
export interface DeliveryRecord extends DeliveryInput, Omit<Allocation, "id" | "status"> {
  allocation_id: string; delta_quantity: string; recorded_at: string; recorded_by: string;
  resolution_status: "pending" | null; notification_pending: boolean;
}
export interface DeliveryItem { allocation: Allocation; record: DeliveryRecord | null }
export interface DeliveryTotal {
  period_id: string; offer_id: string; delivery_date: string; collection_point: string;
  product_id: string; product_name: string; unit: Unit; expected_quantity: string;
  recorded_quantity: string; unrecorded_count: number;
}
export interface DeliveryList { items: DeliveryItem[]; totals: DeliveryTotal[] }
