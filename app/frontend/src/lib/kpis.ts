export interface Measure {
  currency: string; subscribed_value: string; delivered_value: string;
  average_subscribed_value: string | null; coproducer_count: number;
  allocation_count: number; recorded_count: number; unrecorded_count: number;
  producer_id?: string; producer_name?: string; delivery_date?: string; collection_point?: string;
}
export interface Kpis {
  period_id: string; period_name: string; formula_version: string;
  summary: Measure[]; deliveries: Measure[]; producers: Measure[]; producer_deliveries: Measure[];
}
