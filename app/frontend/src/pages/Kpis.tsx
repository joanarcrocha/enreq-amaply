import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api } from "../lib/api";
import type { Kpis as Result, Measure } from "../lib/kpis";

export default function Kpis() {
  const { t, i18n } = useTranslation();
  const [periods, setPeriods] = useState<{id: string; name: string}[]>([]);
  const [period, setPeriod] = useState("");
  const [data, setData] = useState<Result | null>(null);
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    const control = new AbortController();
    api<{id:string;name:string}[]>("/periods", {signal:control.signal}).then(rows => {
      setPeriods(rows); setPeriod(selected => rows.some(p => p.id === selected) ? selected : rows[0]?.id ?? "");
      if (!rows.length) setLoading(false);
    }).catch(() => { if (!control.signal.aborted) { setError(true); setLoading(false); } });
    return () => control.abort();
  }, [revision]);
  useEffect(() => {
    if (!period) { setData(null); return; }
    const control = new AbortController();
    setLoading(true); setError(false); setData(null);
    api<Result>(`/kpis?period_id=${encodeURIComponent(period)}`, {signal:control.signal})
      .then(setData).catch(() => { if (!control.signal.aborted) setError(true); })
      .finally(() => { if (!control.signal.aborted) setLoading(false); });
    return () => control.abort();
  }, [period, revision]);
  const money = (value: string | null, currency: string) => value === null ? t("kpi.none")
    : new Intl.NumberFormat(i18n.language, {style:"currency",currency}).format(Number(value));
  const measures = (row: Measure) => <dl className="kpi-values">
    <div><dt>{t("kpi.delivered")}</dt><dd>{money(row.delivered_value,row.currency)}</dd></div>
    <div><dt>{t("kpi.subscribed")}</dt><dd>{money(row.subscribed_value,row.currency)}</dd></div>
    <div><dt>{t("kpi.average")}</dt><dd>{money(row.average_subscribed_value,row.currency)}</dd></div>
    <div><dt>{t("kpi.members")}</dt><dd>{row.coproducer_count}</dd></div>
    <div><dt>{t("kpi.recorded")}</dt><dd>{row.recorded_count}</dd></div>
    <div><dt>{t("kpi.unrecorded")}</dt><dd>{row.unrecorded_count}</dd></div>
  </dl>;
  const date = (value: string) => new Intl.DateTimeFormat(i18n.language,{dateStyle:"medium",timeZone:"UTC"}).format(new Date(value+"T12:00:00Z"));
  return <><div className="hero"><h1>{t("modules.kpis.title")}</h1><p>{t("kpi.subtitle")}</p></div>
    <div className="glass delivery-filters"><label className="field">{t("kpi.period")}<select aria-label={t("kpi.period")} value={period} onChange={e=>setPeriod(e.target.value)}>
      <option value="">{t("kpi.choose")}</option>{periods.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
      <button className="btn btn-ghost" onClick={()=>setRevision(n=>n+1)}>{t("kpi.reload")}</button></div>
    <p>{t("kpi.formula")}</p>
    {error ? <p role="alert" className="error">{t("kpi.error")}</p> : loading ? <p role="status">{t("kpi.loading")}</p>
      : !data || data.summary.length===0 ? <p className="glass catalogue-editor">{t("kpi.empty")}</p> : <>
        <section><h2>{t("kpi.summary")}</h2><div className="grid">{data.summary.map(row=><article className="glass delivery-card" key={row.currency}><h3>{data.period_name} · {row.currency}</h3>{measures(row)}</article>)}</div></section>
        {(["deliveries","producers","producer_deliveries"] as const).map(group=><section key={group}><h2>{t(`kpi.${group}`)}</h2><div className="grid">{data[group].map((row,index)=><article className="glass delivery-card" key={index}>
          {row.producer_name && <h3>{row.producer_name}</h3>}{row.delivery_date && <p>{date(row.delivery_date)} · {row.collection_point}</p>}{measures(row)}</article>)}</div></section>)}
      </>}
  </>;
}
