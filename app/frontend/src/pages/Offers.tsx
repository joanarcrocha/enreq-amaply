import { CSSProperties, useCallback, useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";
import type { Product } from "../lib/catalogue";
import { INSTALLMENT_CHOICES, OfferInput, PAYMENT_METHODS, Period, ProducerOffer } from "../lib/offers";

// S1-US3: the producer creates the offer of a subscription period: delivery dates, products
// from their catalogue (with the agreed price), payment methods and instalment options.
// Same visual language as the US4 page so the two sides of the offer look alike.

const KNOWN_ERRORS = ["period_not_found", "period_closed", "product_not_in_catalogue", "stale_product",
  "date_not_in_period", "duplicate_date", "duplicate_product", "offer_not_found", "already_published"];

const selectStyle: CSSProperties = {
  font: "inherit", padding: 12, borderRadius: 12, border: "1px solid var(--line)", background: "white", color: "var(--ink)", width: "100%",
};
const card: CSSProperties = { padding: 24, minWidth: 0 };
const heading: CSSProperties = { textAlign: "center", fontSize: "1.05rem", fontWeight: 600, letterSpacing: "normal", margin: "0 0 20px" };
const stack: CSSProperties = { display: "grid", gap: 16 };
const buttons: CSSProperties = { display: "flex", gap: 8, justifyContent: "center", flexWrap: "wrap" };
const message: CSSProperties = { margin: 0, padding: "12px 16px", borderRadius: 14, fontSize: "0.9rem", fontWeight: 500, textAlign: "center" };
const box: CSSProperties = {
  padding: "14px 16px", borderRadius: 14, background: "rgba(255, 255, 255, 0.7)", border: "1px solid var(--line)", display: "grid", gap: 8,
};
const soft: CSSProperties = { color: "var(--ink-soft)" };
const chips: CSSProperties = { display: "flex", flexWrap: "wrap", gap: 8 };
const check: CSSProperties = { display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.9rem", color: "var(--ink)" };

interface Line { selected: boolean; price: string; dates: string[] }

export default function Offers() {
  const { t, i18n } = useTranslation();
  const [periods, setPeriods] = useState<Period[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [offers, setOffers] = useState<ProducerOffer[]>([]);
  const [periodId, setPeriodId] = useState("");
  const [point, setPoint] = useState("");
  const [lines, setLines] = useState<Record<string, Line>>({});
  const [methods, setMethods] = useState<string[]>([...PAYMENT_METHODS]);
  const [installments, setInstallments] = useState<number[]>([1]);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  const amount = (value: string) => new Intl.NumberFormat(i18n.language, { style: "currency", currency: "EUR" }).format(Number(value));
  const day = (iso: string) =>
    new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso + "T12:00:00Z"));
  const unit = (u: string) => t(`catalogue.units.${u}`);
  const today = new Date().toISOString().slice(0, 10);

  const load = useCallback(async () => {
    try {
      const [p, c, o] = await Promise.all([
        api<Period[]>("/periods"),
        api<{ items: Product[] }>("/catalogue"),
        api<ProducerOffer[]>("/offers"),
      ]);
      setPeriods(p);
      setProducts(c.items);
      setOffers(o);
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

  const open = periods.filter((p) => p.end_date >= today);
  const period = open.find((p) => p.id === periodId);

  function choosePeriod(id: string) {
    setPeriodId(id);
    setInfo("");
    setError("");
    const next = open.find((p) => p.id === id);
    // Every product starts unselected, with the catalogue price and all delivery dates of the period.
    setLines(Object.fromEntries(products.map((p) => [p.id, {
      selected: false, price: p.reference_price.amount, dates: next ? [...next.delivery_dates] : [],
    }])));
  }

  const setLine = (id: string, patch: Partial<Line>) => setLines({ ...lines, [id]: { ...lines[id], ...patch } });
  const toggle = <T,>(list: T[], value: T) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value]);

  const chosen = useMemo(() => products.filter((p) => lines[p.id]?.selected), [products, lines]);

  function validate(): string {
    if (!period) return "no_period";
    if (!point.trim()) return "no_point";
    if (chosen.length === 0) return "no_products";
    if (chosen.some((p) => lines[p.id].dates.length === 0)) return "no_dates";
    if (chosen.some((p) => !/^\d{1,10}(\.\d{1,2})?$/.test(lines[p.id].price))) return "bad_price";
    if (methods.length === 0) return "no_methods";
    if (installments.length === 0) return "no_installments";
    return "";
  }

  async function save(publish: boolean) {
    const problem = validate();
    if (problem) {
      setError(problem);
      return;
    }
    const body: OfferInput = {
      period_id: periodId,
      collection_point: point.trim(),
      items: chosen.map((p) => ({
        product_id: p.id, product_version: p.version,
        unit_price: { amount: Number(lines[p.id].price).toFixed(2), currency: "EUR" }, delivery_dates: lines[p.id].dates,
      })),
      payment_methods: methods,
      installment_options: [...installments].sort((a, b) => a - b),
      publish,
    };
    setBusy(true);
    setError("");
    setInfo("");
    try {
      await api("/offers", { method: "POST", body: JSON.stringify(body) });
      setPeriodId("");
      setPoint("");
      setLines({});
      await load();
      setInfo(publish ? "published" : "drafted"); // after the list is refreshed, so both appear together
    } catch (e) {
      const code = e instanceof ApiError && KNOWN_ERRORS.includes(e.message) ? e.message : "request_failed";
      setError(code);
      if (code === "stale_product") await load(); // the catalogue changed: refresh versions and prices
    } finally {
      setBusy(false);
    }
  }

  async function publish(id: string) {
    setBusy(true);
    setError("");
    try {
      await api(`/offers/${id}/publish`, { method: "POST" });
      await load();
      setInfo("published");
    } catch (e) {
      setError(e instanceof ApiError && KNOWN_ERRORS.includes(e.message) ? e.message : "request_failed");
    } finally {
      setBusy(false);
    }
  }

  const alerts = (
    <>
      {error && <p role="alert" style={{ ...message, background: "#fff0ec", color: "#b42318" }}>{t(`offers.errors.${error}`)}</p>}
      {info && <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>{t(`offers.info.${info}`)}</p>}
    </>
  );

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 18, alignItems: "start" }}>
      <section className="glass" style={card}>
        <h2 style={heading}>{t("offers.new")}</h2>
        {loading ? (
          <p style={{ textAlign: "center" }}>{t("offers.loading")}</p>
        ) : open.length === 0 || products.length === 0 ? (
          <div style={stack}>
            <p style={{ textAlign: "center", margin: 0 }}>{t(open.length === 0 ? "offers.noPeriods" : "offers.noProducts")}</p>
            {alerts}
          </div>
        ) : (
          <form onSubmit={(e) => { e.preventDefault(); void save(true); }} noValidate style={stack}>
            <label className="field">
              {t("offers.period")}
              <select style={selectStyle} value={periodId} onChange={(e) => choosePeriod(e.target.value)}>
                <option value="">{t("offers.choosePeriod")}</option>
                {open.map((p) => (
                  <option key={p.id} value={p.id}>{p.name} · {day(p.start_date)} – {day(p.end_date)}</option>
                ))}
              </select>
            </label>
            {period && (
              <>
                <label className="field">
                  {t("offers.collectionPoint")}
                  <input value={point} maxLength={120} onChange={(e) => setPoint(e.target.value)} placeholder={t("offers.collectionPlaceholder")} />
                </label>

                <fieldset style={{ ...box, margin: 0 }}>
                  <legend style={{ ...soft, fontSize: "0.85rem", fontWeight: 500 }}>{t("offers.products")}</legend>
                  {products.map((p) => {
                    const line = lines[p.id];
                    if (!line) return null;
                    return (
                      <div key={p.id} style={{ display: "grid", gap: 8, paddingBottom: 8, borderBottom: "1px solid var(--line)" }}>
                        <label style={check}>
                          <input type="checkbox" checked={line.selected} onChange={() => setLine(p.id, { selected: !line.selected })} />
                          <strong>{p.name}</strong>
                          <span style={soft}>· {t(p.kind === "composite" || p.delivery_unit === "basket" ? "offers.basket" : "offers.individual")}</span>
                        </label>
                        {line.selected && (
                          <>
                            <label className="field">
                              {t("offers.price", { unit: unit(p.delivery_unit), reference: amount(p.reference_price.amount) })}
                              <input type="number" min="0" step="0.01" inputMode="decimal" value={line.price}
                                onChange={(e) => setLine(p.id, { price: e.target.value })} />
                            </label>
                            <div style={chips} role="group" aria-label={t("offers.dates")}>
                              {period.delivery_dates.map((d) => (
                                <label key={d} style={check}>
                                  <input type="checkbox" checked={line.dates.includes(d)} onChange={() => setLine(p.id, { dates: toggle(line.dates, d) })} />
                                  {day(d)}
                                </label>
                              ))}
                            </div>
                          </>
                        )}
                      </div>
                    );
                  })}
                </fieldset>

                <fieldset style={{ ...box, margin: 0 }}>
                  <legend style={{ ...soft, fontSize: "0.85rem", fontWeight: 500 }}>{t("offers.methods")}</legend>
                  <div style={chips}>
                    {PAYMENT_METHODS.map((m) => (
                      <label key={m} style={check}>
                        <input type="checkbox" checked={methods.includes(m)} onChange={() => setMethods(toggle(methods, m))} />
                        {t(`subscriptions.methods.${m}`)}
                      </label>
                    ))}
                  </div>
                </fieldset>

                <fieldset style={{ ...box, margin: 0 }}>
                  <legend style={{ ...soft, fontSize: "0.85rem", fontWeight: 500 }}>{t("offers.installments")}</legend>
                  <div style={chips}>
                    {INSTALLMENT_CHOICES.map((n) => (
                      <label key={n} style={check}>
                        <input type="checkbox" checked={installments.includes(n)} onChange={() => setInstallments(toggle(installments, n))} />
                        {t("subscriptions.installmentsOption", { count: n })}
                      </label>
                    ))}
                  </div>
                </fieldset>
              </>
            )}
            {alerts}
            {period && (
              <div style={buttons}>
                <button className="btn btn-ghost" type="button" disabled={busy} onClick={() => void save(false)}>{t("offers.saveDraft")}</button>
                <button className="btn" type="submit" disabled={busy}>{t(busy ? "offers.saving" : "offers.publish")}</button>
              </div>
            )}
          </form>
        )}
      </section>

      <section className="glass" style={card}>
        <h2 style={heading}>{t("offers.mine")}</h2>
        {loading ? (
          <p style={{ textAlign: "center" }}>{t("offers.loading")}</p>
        ) : offers.length === 0 ? (
          <p style={{ textAlign: "center" }}>{t("offers.none")}</p>
        ) : (
          <div style={stack}>
            {offers.map((o) => (
              <div key={o.id} style={box}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 8, alignItems: "center" }}>
                  <strong>{o.period_name}</strong>
                  <span className="badge">{t(`offers.status.${o.status}`)}</span>
                </div>
                <span style={soft}>{o.collection_point}</span>
                <ul style={{ margin: 0, paddingLeft: 18 }}>
                  {o.items.map((it) => (
                    <li key={it.product_id} style={{ fontSize: "0.9rem" }}>
                      {it.product_name} · {amount(it.unit_price.amount)} / {unit(it.unit)} · {it.delivery_dates.map(day).join(", ")}
                    </li>
                  ))}
                </ul>
                <span style={{ ...soft, fontSize: "0.85rem" }}>
                  {o.payment_methods.map((m) => t(`subscriptions.methods.${m}`)).join(", ")} ·{" "}
                  {o.installment_options.map((n) => t("subscriptions.installmentsOption", { count: n })).join(", ")}
                </span>
                {o.status === "draft" && (
                  <button className="btn" style={{ justifySelf: "center" }} disabled={busy} onClick={() => void publish(o.id)}>
                    {t("offers.publish")}
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
