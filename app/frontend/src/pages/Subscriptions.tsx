import { CSSProperties, FormEvent, useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";
import type { AvailableOffer, Subscription, SubscriptionInput } from "../lib/subscriptions";

// S1-US4: the co-producer subscribes to an offer: quantities per product and delivery date,
// plus payment method and number of instalments. The server is the source of truth for the
// price and total; the total shown while typing is only a preview.

const KNOWN_ERRORS = ["offer_not_found", "period_not_found", "period_not_open", "period_closed", "already_subscribed",
  "product_not_in_offer", "date_not_offered", "payment_method_not_offered", "installments_not_offered",
  "duplicate_product", "duplicate_date", "offer_data_invalid"];

const selectStyle: CSSProperties = {
  font: "inherit", padding: 12, borderRadius: 12, border: "1px solid var(--line)", background: "white", color: "var(--ink)", width: "100%",
};

const card: CSSProperties = { padding: 24, minWidth: 0 };
const heading: CSSProperties = { textAlign: "center", fontSize: "1.05rem", fontWeight: 600, letterSpacing: "normal", margin: "0 0 20px" };
const stack: CSSProperties = { display: "grid", gap: 16 };
const twoColumns: CSSProperties = { display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 14 };
const buttons: CSSProperties = { display: "grid", gap: 8, justifyItems: "center" };
const buttonSize: CSSProperties = { minWidth: 200 };
const message: CSSProperties = { margin: 0, padding: "12px 16px", borderRadius: 14, fontSize: "0.9rem", fontWeight: 500, textAlign: "center" };
const item: CSSProperties = {
  padding: "14px 16px", borderRadius: 14, background: "rgba(255, 255, 255, 0.7)",
  border: "1px solid var(--line)", display: "grid", gap: 6,
};
const soft: CSSProperties = { color: "var(--ink-soft)" };

const keyOf = (productId: string, date: string) => `${productId}|${date}`;
const cents = (quantity: string, price: string) => Math.round(Number(quantity || 0) * Number(price) * 100);

export default function Subscriptions() {
  const { t, i18n } = useTranslation();
  const [offers, setOffers] = useState<AvailableOffer[]>([]);
  const [mine, setMine] = useState<Subscription[]>([]);
  const [offerId, setOfferId] = useState("");
  const [quantities, setQuantities] = useState<Record<string, string>>({});
  const [method, setMethod] = useState("");
  const [installments, setInstallments] = useState(1);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  const money = (value: number) => new Intl.NumberFormat(i18n.language, { style: "currency", currency: "EUR" }).format(value);
  const amount = (value: string) => money(Number(value));
  const day = (iso: string) =>
    new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso + "T12:00:00Z"));
  const number = (value: string) => new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 3 }).format(Number(value));
  const methodLabel = (m: string) => t(`subscriptions.methods.${m}`, { defaultValue: m });

  const load = useCallback(async () => {
    try {
      const [available, subscriptions] = await Promise.all([
        api<AvailableOffer[]>("/subscriptions/available-offers"),
        api<Subscription[]>("/subscriptions"),
      ]);
      setOffers(available);
      setMine(subscriptions);
      setError("");
    } catch {
      setError("request_failed");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const selectable = offers.filter((o) => o.period.open && !o.subscription_id);
  const selected = selectable.find((o) => o.offer.id === offerId);

  function choose(id: string) {
    setOfferId(id);
    setQuantities({});
    setSaved(false);
    setError("");
    const next = selectable.find((o) => o.offer.id === id);
    setMethod(next?.offer.payment_methods[0] ?? "");
    setInstallments(next?.offer.installment_options[0] ?? 1);
  }

  const totalCents = selected
    ? selected.offer.items.reduce(
        (sum, item) =>
          sum + item.delivery_dates.reduce((s, d) => s + cents(quantities[keyOf(item.product_id, d)] ?? "", item.unit_price.amount), 0),
        0)
    : 0;

  async function submit(ev: FormEvent) {
    ev.preventDefault();
    if (!selected) return;
    const lines = selected.offer.items
      .map((item) => ({
        product_id: item.product_id,
        deliveries: item.delivery_dates
          .filter((d) => Number(quantities[keyOf(item.product_id, d)] || 0) > 0)
          .map((d) => ({ delivery_date: d, quantity: quantities[keyOf(item.product_id, d)] })),
      }))
      .filter((line) => line.deliveries.length > 0);
    if (lines.length === 0) {
      setError("no_quantity");
      return;
    }
    const body: SubscriptionInput = { offer_id: selected.offer.id, lines, payment: { method, installments } };
    setBusy(true);
    setError("");
    setSaved(false);
    try {
      await api("/subscriptions", { method: "POST", body: JSON.stringify(body) });
      setSaved(true);
      setOfferId("");
      setQuantities({});
      await load();
    } catch (e) {
      setError(e instanceof ApiError && KNOWN_ERRORS.includes(e.message) ? e.message : "request_failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 18, alignItems: "start" }}>
      <section className="glass" style={card}>
        <h2 style={heading}>{t("subscriptions.new")}</h2>
        {loading ? (
          <p style={{ textAlign: "center" }}>{t("subscriptions.loading")}</p>
        ) : selectable.length === 0 ? (
          <div style={stack}>
            <p style={{ textAlign: "center", margin: 0 }}>{t("subscriptions.noOffers")}</p>
            {error && <p role="alert" style={{ ...message, background: "#fff0ec", color: "#b42318" }}>{t(`subscriptions.errors.${error}`)}</p>}
            {saved && <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>{t("subscriptions.saved")}</p>}
          </div>
        ) : (
          <form onSubmit={submit} noValidate style={stack}>
            <label className="field">
              {t("subscriptions.offer")}
              <select style={selectStyle} value={offerId} onChange={(e) => choose(e.target.value)}>
                <option value="">{t("subscriptions.choose")}</option>
                {selectable.map((o) => (
                  <option key={o.offer.id} value={o.offer.id}>
                    {o.period.name} · {o.offer.collection_point}
                  </option>
                ))}
              </select>
            </label>
            {selected && (
              <>
                <p style={{ ...soft, textAlign: "center", margin: 0 }}>
                  {t("subscriptions.collection")}: <strong>{selected.offer.collection_point}</strong> ·{" "}
                  {t("subscriptions.period")}: {day(selected.period.start_date)} – {day(selected.period.end_date)}
                </p>
                {selected.offer.items.map((it) => (
                  <div key={it.product_id} style={item}>
                    <strong style={{ textAlign: "center" }}>
                      {it.product_name} · {amount(it.unit_price.amount)} / {t(`catalogue.units.${it.unit}`)}
                    </strong>
                    <div style={twoColumns}>
                      {it.delivery_dates.map((d) => (
                        <label key={d} className="field">
                          {day(d)} ({t(`catalogue.units.${it.unit}`)})
                          <input
                            type="number" min="0" max="999999999.999" step="0.001" inputMode="decimal"
                            value={quantities[keyOf(it.product_id, d)] ?? ""}
                            onChange={(e) => setQuantities({ ...quantities, [keyOf(it.product_id, d)]: e.target.value })}
                          />
                        </label>
                      ))}
                    </div>
                  </div>
                ))}
                <div style={twoColumns}>
                  <label className="field">
                    {t("subscriptions.method")}
                    <select style={selectStyle} value={method} onChange={(e) => setMethod(e.target.value)}>
                      {selected.offer.payment_methods.map((m) => (
                        <option key={m} value={m}>{methodLabel(m)}</option>
                      ))}
                    </select>
                  </label>
                  <label className="field">
                    {t("subscriptions.installments")}
                    <select style={selectStyle} value={installments} onChange={(e) => setInstallments(Number(e.target.value))}>
                      {selected.offer.installment_options.map((n) => (
                        <option key={n} value={n}>{t("subscriptions.installmentsOption", { count: n })}</option>
                      ))}
                    </select>
                  </label>
                </div>
                <p style={{ textAlign: "center", margin: 0 }}>
                  {t("subscriptions.totalPreview")}: <strong>{money(totalCents / 100)}</strong>
                </p>
              </>
            )}
            {error && <p role="alert" style={{ ...message, background: "#fff0ec", color: "#b42318" }}>{t(`subscriptions.errors.${error}`)}</p>}
            {saved && <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>{t("subscriptions.saved")}</p>}
            {selected && (
              <div style={buttons}>
                <button className="btn" style={buttonSize} type="submit" disabled={busy}>
                  {t(busy ? "subscriptions.saving" : "subscriptions.submit")}
                </button>
              </div>
            )}
          </form>
        )}
      </section>

      <section className="glass" style={card}>
        <h2 style={heading}>{t("subscriptions.mine")}</h2>
        {loading ? (
          <p style={{ textAlign: "center" }}>{t("subscriptions.loading")}</p>
        ) : mine.length === 0 ? (
          <p style={{ textAlign: "center" }}>{t("subscriptions.none")}</p>
        ) : (
          <div style={stack}>
            {mine.map((s) => (
              <div key={s.id} style={item}>
                <strong>{amount(s.total_amount)}</strong>
                <span style={soft}>
                  {methodLabel(s.payment.method)} · {t("subscriptions.installmentsOption", { count: s.payment.installments })}
                </span>
                <span className="badge" style={{ justifySelf: "start" }}>{s.collection_point}</span>
                {s.lines.map((line) => (
                  <div key={line.product_id}>
                    <strong>{line.product_name}</strong>
                    <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                      {line.deliveries.map((d) => (
                        <li key={d.delivery_date} style={{ fontSize: "0.9rem" }}>
                          {day(d.delivery_date)}: {number(d.quantity)} {t(`catalogue.units.${line.unit}`)} · {amount(d.amount)}
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
