export const UNITS = ["kg", "g", "l", "ml", "unit", "basket"] as const;
export type Unit = typeof UNITS[number];
export interface Component { product_id: string; quantity: string | null; unit: Unit;
  quantity_min?: string | null; quantity_max?: string | null }
export interface ProductInput {
  kind: "simple" | "composite";
  name: string;
  description: string;
  image_path: string;
  delivery_unit: Unit;
  reference_price: { amount: string; currency: "EUR" };
  components: Component[];
}
export interface Product extends ProductInput {
  id: string; producer_id: string; amap_id: string; version: number;
  created_at: string; updated_at: string;
}
