import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";
import type { Product } from "../lib/catalogue";
import type { DeliveryInput, DeliveryItem, DeliveryList, Resolution } from "../lib/deliveries";

function DeliveryRow({ item, products, onSaved }: { item: DeliveryItem; products: Product[]; onSaved: () => void }) {
  const { t, i18n } = useTranslation();
  const { allocation: a, record } = item;
  const [actual, setActual] = useState("");
  const [kind, setKind] = useState<Resolution["kind"]>("credit");
  const [replacement, setReplacement] = useState("");
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const shortage = actual !== "" && Number(actual) < Number(a.expected_quantity);
  const quantity = (value: string) => new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 3 }).format(Number(value));
  const day = new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(a.delivery_date + "T12:00:00Z"));
  const save = async (e?: FormEvent) => {
    e?.preventDefault(); setBusy(true); setError("");
    const body: DeliveryInput = record ? { actual_quantity: record.actual_quantity, resolution: record.resolution, note: record.note }
      : { actual_quantity: actual, note, resolution: shortage ? { kind, replacement_product_id: kind === "replacement" ? replacement : null } : null };
    try { await api(`/deliveries/${encodeURIComponent(a.id)}`, { method: "PUT", body: JSON.stringify(body) }); onSaved(); }
    catch (e) {
      const code = e instanceof ApiError && ["delivery_already_recorded", "allocation_not_found", "future_delivery", "invalid_replacement", "resolution_required_for_shortage_only"].includes(e.message) ? e.message : "request_failed";
      setError(code);
    } finally { setBusy(false); }
  };
  return <article className="glass delivery-card">
    <header><span className="badge">{day}</span><h2>{a.product_name}</h2><p>{a.coproducer_name} · {a.collection_point}</p></header>
    <dl className="delivery-values"><div><dt>{t("delivery.expected")}</dt><dd>{quantity(a.expected_quantity)} {t(`catalogue.units.${a.unit}`)}</dd></div>
      <div><dt>{t("delivery.actual")}</dt><dd>{record ? `${quantity(record.actual_quantity)} ${t(`catalogue.units.${a.unit}`)}` : t("delivery.unrecorded")}</dd></div>
      {record && <div><dt>{t("delivery.difference")}</dt><dd>{quantity(record.delta_quantity)} {t(`catalogue.units.${a.unit}`)}</dd></div>}</dl>
    {error && <p className="error" role="alert">{t(`delivery.errors.${error}`)}</p>}
    {record ? <>
      <p className="delivery-status">{t("delivery.recorded")}</p>
      {record.resolution && <p>{t(`delivery.${record.resolution.kind}`)} — {t("delivery.pending")}
        {record.resolution.replacement_product_id && ` (${products.find(p => p.id === record.resolution?.replacement_product_id)?.name ?? record.resolution.replacement_product_id})`}</p>}
      {record.note && <p>{record.note}</p>}
      {record.notification_pending && <><p role="status">{t("delivery.notificationPending")}</p><button disabled={busy} className="btn btn-ghost" onClick={() => void save()}>{t("delivery.retry")}</button></>}
    </> : <form onSubmit={save}><fieldset className="delivery-fields" disabled={busy}>
      <label className="field">{t("delivery.actualInput")} ({t(`catalogue.units.${a.unit}`)})<input type="number" required min="0" max="999999999.999" step="0.001" value={actual} onChange={e => setActual(e.target.value)} /></label>
      {shortage && <><p>{t("delivery.shortageHint")}</p><label className="field">{t("delivery.resolution")}<select aria-label={t("delivery.resolution")} value={kind} onChange={e => setKind(e.target.value as Resolution["kind"])}>
        <option value="credit">{t("delivery.credit")}</option><option value="refund">{t("delivery.refund")}</option><option value="replacement">{t("delivery.replacement")}</option></select></label>
        {kind === "replacement" && <label className="field">{t("delivery.replacementProduct")}<select aria-label={t("delivery.replacementProduct")} required value={replacement} onChange={e => setReplacement(e.target.value)}>
          <option value="">{t("delivery.choose")}</option>{products.map(p => <option value={p.id} key={p.id}>{p.name}</option>)}</select></label>}</>}
      <label className="field">{t("delivery.note")}<textarea rows={2} maxLength={1000} value={note} onChange={e => setNote(e.target.value)} /></label>
      <small>{t("delivery.finalHint")}</small><button className="btn" type="submit">{t(busy ? "delivery.saving" : "delivery.record")}</button>
    </fieldset></form>}
  </article>;
}

export default function Deliveries() {
  const { t, i18n } = useTranslation();
  const [data, setData] = useState<DeliveryList>({ items: [], totals: [] });
  const [products, setProducts] = useState<Product[]>([]);
  const [date, setDate] = useState("");
  const [period, setPeriod] = useState("");
  const [revision, setRevision] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const reload = () => setRevision(n => n + 1);
  useEffect(() => {
    const controller = new AbortController();
    setLoading(true); setError(false);
    const query = new URLSearchParams();
    if (date) query.set("delivery_date", date);
    if (period.trim()) query.set("period_id", period.trim());
    Promise.all([api<DeliveryList>(`/deliveries?${query}`, { signal: controller.signal }),
      api<{ items: Product[] }>("/catalogue", { signal: controller.signal })])
      .then(([deliveries, catalogue]) => { setData(deliveries); setProducts(catalogue.items); })
      .catch(() => { if (!controller.signal.aborted) setError(true); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [date, period, revision]);
  return <><div className="hero"><h1>{t("modules.deliveries.title")}</h1><p>{t("delivery.subtitle")}</p></div>
    <div className="glass delivery-filters"><label className="field">{t("delivery.date")}<input type="date" value={date} onChange={e => setDate(e.target.value)} /></label>
      <label className="field">{t("delivery.period")}<input value={period} onChange={e => setPeriod(e.target.value)} /></label>
      <button className="btn btn-ghost" onClick={reload}>{t("delivery.reload")}</button></div>
    {error ? <p className="error" role="alert">{t("delivery.errors.request_failed")}</p> : loading ? <p role="status">{t("delivery.loading")}</p> : <>
      {data.items.length === 0 && <p className="glass catalogue-editor">{t("delivery.empty")}</p>}
      {data.totals.length > 0 && <section className="glass delivery-totals"><h2>{t("delivery.totals")}</h2><p>{t("delivery.totalsHint")}</p>
        <ul>{data.totals.map((total, index) => <li key={index}><strong>{total.product_name}</strong> · {new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(total.delivery_date + "T12:00:00Z"))} · {total.collection_point} · {total.offer_id}<br />
          {t("delivery.expected")}: {new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 3 }).format(Number(total.expected_quantity))} {t(`catalogue.units.${total.unit}`)}; {t("delivery.actual")}: {new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 3 }).format(Number(total.recorded_quantity))} {t(`catalogue.units.${total.unit}`)}; {t("delivery.remaining")}: {total.unrecorded_count}</li>)}</ul></section>}
      <div className="grid">{data.items.map(item => <DeliveryRow key={`${item.allocation.id}-${revision}`} item={item} products={products} onSaved={reload} />)}</div>
    </>}
  </>;
}
