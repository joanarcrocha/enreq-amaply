export interface SettlementLine {
  allocation_id: string; product_name: string; delivery_date: string; quantity: string; unit: string;
  unit_price: string; amount: string; basis: "delivered" | "subscribed";
}
export interface CoproducerBalance {
  party_id: string; name: string; carry_in: string; charged: string; paid: string; balance: string;
  amount_payable: string; credit: string; lines: SettlementLine[];
}
export interface ProducerBalance {
  party_id: string; name: string; carry_in: string; earned: string; paid: string; balance: string;
  amount_receivable: string; overpaid: string;
}
export interface Settlement {
  id: string; period_id: string; period_name: string; version: number; as_of: string; calculated_at: string;
  previous_settlement_id: string | null; coproducers: CoproducerBalance[]; producers: ProducerBalance[];
  summary: { total_charged: string; total_payable: string; total_receivable: string; estimated_lines: number; pending_lines: number };
}
export interface Party { id: string; name: string; role: "coproducer" | "producer" }
export interface Payment { id: string; party_id: string; party_name: string; party_role: string; period_id: string; amount: string; note: string; recorded_at: string }
export interface PeriodSummary { id: string; name: string; start_date: string; end_date: string }
