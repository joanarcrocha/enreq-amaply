import { CSSProperties, FormEvent, useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";
import type { Party, Payment, PeriodSummary, Settlement } from "../lib/billing";

// S1-US5: the AMAP manager triggers the calculation of what each co-producer must pay and
// what each producer must receive for a period. Every calculation is a new version; earlier
// versions stay in the history. Payments are recorded here because no other story records them.

const KNOWN_ERRORS = ["period_not_found", "nothing_to_settle", "party_not_found", "concurrent_settlement"];
const card: CSSProperties = { padding: 24, minWidth: 0 };
const heading: CSSProperties = { textAlign: "center", fontSize: "1.05rem", fontWeight: 600, letterSpacing: "normal", margin: "0 0 20px" };
const subheading: CSSProperties = { textAlign: "center", fontSize: "0.95rem", fontWeight: 600, letterSpacing: "normal", margin: "24px 0 10px" };
const stack: CSSProperties = { display: "grid", gap: 16 };
const twoColumns: CSSProperties = { display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 14 };
const buttons: CSSProperties = { display: "grid", gap: 8, justifyItems: "center" };
const buttonSize: CSSProperties = { minWidth: 200 };
const message: CSSProperties = { margin: 0, padding: "12px 16px", borderRadius: 14, fontSize: "0.9rem", fontWeight: 500, textAlign: "center" };
const item: CSSProperties = {
  padding: "14px 16px", borderRadius: 14, background: "rgba(255, 255, 255, 0.7)",
  border: "1px solid var(--line)", display: "grid", gap: 4,
};
const soft: CSSProperties = { color: "var(--ink-soft)", textAlign: "center", margin: 0 };
const selectStyle: CSSProperties = {
  font: "inherit", padding: 12, borderRadius: 12, border: "1px solid var(--line)", background: "white", color: "var(--ink)", width: "100%",
};
const fieldBox: CSSProperties = { minWidth: 0 };
const inputBox: CSSProperties = { width: "100%", boxSizing: "border-box" };
const wrap: CSSProperties = { overflowX: "auto" };
const table: CSSProperties = { width: "100%", borderCollapse: "collapse", fontSize: "0.9rem" };
const cell: CSSProperties = { padding: "8px 10px", textAlign: "right", whiteSpace: "nowrap", borderBottom: "1px solid var(--line)" };
const head: CSSProperties = { ...cell, textAlign: "left" };
const headRow: CSSProperties = { ...cell, color: "var(--ink-soft)", fontWeight: 600 };

export default function Billing() {
  const { t, i18n } = useTranslation();
  const [periods, setPeriods] = useState<PeriodSummary[]>([]);
  const [periodId, setPeriodId] = useState("");
  const [versions, setVersions] = useState<Settlement[]>([]);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [parties, setParties] = useState<Party[]>([]);
  const [partyId, setPartyId] = useState("");
  const [amountInput, setAmountInput] = useState("");
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [busy, setBusy] = useState(false);

  const money = (value: string) =>
    new Intl.NumberFormat(i18n.language, { style: "currency", currency: "EUR" }).format(Number(value));
  const day = (iso: string) =>
    new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso + "T12:00:00Z"));
  const fail = (e: unknown) => setError(e instanceof ApiError && KNOWN_ERRORS.includes(e.message) ? e.message : "request_failed");

  useEffect(() => {
    Promise.all([api<PeriodSummary[]>("/periods"), api<Party[]>("/billing/parties")])
      .then(([p, who]) => {
        setPeriods(p);
        setParties(who);
        if (p.length > 0) setPeriodId(p[0].id);
      })
      .catch(() => setError("request_failed"));
  }, []);

  const loadPeriod = useCallback(async (id: string) => {
    if (!id) return;
    try {
      const query = `?period_id=${encodeURIComponent(id)}`;
      const [v, p] = await Promise.all([api<Settlement[]>(`/billing/settlements${query}`), api<Payment[]>(`/billing/payments${query}`)]);
      setVersions(v);
      setPayments(p);
    } catch {
      setError("request_failed");
    }
  }, []);

  useEffect(() => {
    setInfo("");
    setError("");
    void loadPeriod(periodId);
  }, [periodId, loadPeriod]);

  async function calculate() {
    setBusy(true); setError(""); setInfo("");
    try {
      await api("/billing/settlements", { method: "POST", body: JSON.stringify({ period_id: periodId }) });
      setInfo("calculated");
      await loadPeriod(periodId);
    } catch (e) {
      fail(e);
    } finally {
      setBusy(false);
    }
  }

  async function addPayment(ev: FormEvent) {
    ev.preventDefault();
    setBusy(true); setError(""); setInfo("");
    try {
      await api("/billing/payments", {
        method: "POST",
        body: JSON.stringify({ party_id: partyId, period_id: periodId, amount: amountInput.replace(",", "."), note }),
      });
      setAmountInput(""); setNote("");
      if (versions.length > 0) {
        // The period was already calculated: keep the figures up to date (a new immutable version).
        await api("/billing/settlements", { method: "POST", body: JSON.stringify({ period_id: periodId }) });
        setInfo("payment_recorded_recalculated");
      } else {
        setInfo("payment_recorded");
      }
      await loadPeriod(periodId);
    } catch (e) {
      if (e instanceof ApiError && e.status === 422) setError("invalid_amount");
      else fail(e);
    } finally {
      setBusy(false);
    }
  }

  const latest = versions[0];
  const hasNewerPayments = latest ? payments.some((p) => p.recorded_at > latest.calculated_at) : false;

  return (
    <div style={stack}>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 18, alignItems: "start" }}>
        <section className="glass" style={card}>
          <h2 style={heading}>{t("billing.period")}</h2>
          <div style={stack}>
            <label className="field">
              {t("billing.period")}
              <select style={selectStyle} value={periodId} onChange={(e) => setPeriodId(e.target.value)}>
                {periods.map((p) => (
                  <option key={p.id} value={p.id}>{p.name} ({day(p.start_date)} – {day(p.end_date)})</option>
                ))}
              </select>
            </label>
            <p style={soft}>{t("billing.subtitle")}</p>
            <div style={buttons}>
              <button className="btn" style={buttonSize} onClick={() => void calculate()} disabled={busy || !periodId}>
                {t("billing.calculate")}
              </button>
            </div>
          </div>
        </section>

        <form className="glass" style={card} onSubmit={addPayment} noValidate>
          <h2 style={heading}>{t("billing.paymentsTitle")}</h2>
          <div style={stack}>
            <p style={soft}>{t("billing.paymentsHint")}</p>
            <label className="field">
              {t("billing.party")}
              <select style={selectStyle} value={partyId} onChange={(e) => setPartyId(e.target.value)} required>
                <option value="">{t("billing.chooseParty")}</option>
                {parties.map((p) => (
                  <option key={p.id} value={p.id}>{p.name} ({t(`roles.${p.role}`)})</option>
                ))}
              </select>
            </label>
            <div style={twoColumns}>
              <label className="field" style={fieldBox}>
                {t("billing.amount")}
                <input style={inputBox} inputMode="decimal" value={amountInput} onChange={(e) => setAmountInput(e.target.value)} placeholder="0.00" />
              </label>
              <label className="field" style={fieldBox}>
                {t("billing.note")}
                <input style={inputBox} value={note} maxLength={300} onChange={(e) => setNote(e.target.value)} />
              </label>
            </div>
            <div style={buttons}>
              <button className="btn" style={buttonSize} type="submit" disabled={busy || !partyId || !amountInput}>
                {t("billing.recordPayment")}
              </button>
            </div>
            {payments.length > 0 && (
              <div style={stack}>
                {payments.map((p) => (
                  <div key={p.id} style={item}>
                    <strong>{money(p.amount)}</strong>
                    <span style={{ color: "var(--ink-soft)" }}>
                      {p.party_name} ({t(`roles.${p.party_role}`)}){p.note ? ` · ${p.note}` : ""}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </form>

      </div>

      {error && <p role="alert" style={{ ...message, background: "#fff0ec", color: "#b42318" }}>{t(`billing.errors.${error}`)}</p>}
      {info && <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>{t(`billing.info.${info}`)}</p>}

      <section className="glass" style={card}>
        {!latest ? (
          <>
            <h2 style={heading}>{t("modules.billing.title")}</h2>
            <p style={{ textAlign: "center", margin: 0 }}>{t("billing.none")}</p>
          </>
        ) : (
          <>
            <h2 style={heading}>{t("billing.result", { version: latest.version })}</h2>
            <div style={stack}>
              <p style={soft}>
                {t("billing.calculatedAt", { date: new Date(latest.calculated_at).toLocaleString(i18n.language), asOf: day(latest.as_of) })}
              </p>
              {hasNewerPayments && (
                <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>{t("billing.recalculateHint")}</p>
              )}
              {latest.summary.estimated_lines > 0 && <p style={soft}>{t("billing.estimated", { count: latest.summary.estimated_lines })}</p>}
              {latest.summary.pending_lines > 0 && <p style={soft}>{t("billing.pending", { count: latest.summary.pending_lines })}</p>}
            </div>

            <h3 style={subheading}>{t("billing.coproducers")}</h3>
            <div style={wrap}>
              <table style={table}>
                <thead>
                  <tr>
                    <th style={{ ...headRow, textAlign: "left" }}>{t("billing.name")}</th><th style={headRow}>{t("billing.carryIn")}</th>
                    <th style={headRow}>{t("billing.charged")}</th><th style={headRow}>{t("billing.paid")}</th>
                    <th style={headRow}>{t("billing.payable")}</th><th style={headRow}>{t("billing.credit")}</th>
                  </tr>
                </thead>
                <tbody>
                  {latest.coproducers.map((c) => (
                    <tr key={c.party_id}>
                      <td style={head}>{c.name}</td><td style={cell}>{money(c.carry_in)}</td><td style={cell}>{money(c.charged)}</td>
                      <td style={cell}>{money(c.paid)}</td><td style={cell}><strong>{money(c.amount_payable)}</strong></td>
                      <td style={cell}>{money(c.credit)}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr><td style={head}><strong>{t("billing.total")}</strong></td><td style={cell} /><td style={cell}><strong>{money(latest.summary.total_charged)}</strong></td><td style={cell} />
                    <td style={cell}><strong>{money(latest.summary.total_payable)}</strong></td><td style={cell} /></tr>
                </tfoot>
              </table>
            </div>

            <h3 style={subheading}>{t("billing.producers")}</h3>
            <div style={wrap}>
              <table style={table}>
                <thead>
                  <tr>
                    <th style={{ ...headRow, textAlign: "left" }}>{t("billing.name")}</th><th style={headRow}>{t("billing.carryIn")}</th>
                    <th style={headRow}>{t("billing.earned")}</th><th style={headRow}>{t("billing.paidOut")}</th>
                    <th style={headRow}>{t("billing.receivable")}</th>
                  </tr>
                </thead>
                <tbody>
                  {latest.producers.map((p) => (
                    <tr key={p.party_id}>
                      <td style={head}>{p.name}</td><td style={cell}>{money(p.carry_in)}</td><td style={cell}>{money(p.earned)}</td>
                      <td style={cell}>{money(p.paid)}</td><td style={cell}><strong>{money(p.amount_receivable)}</strong></td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr><td style={head}><strong>{t("billing.total")}</strong></td><td style={cell} /><td style={cell} /><td style={cell} />
                    <td style={cell}><strong>{money(latest.summary.total_receivable)}</strong></td></tr>
                </tfoot>
              </table>
            </div>

            {versions.length > 1 && <p style={{ ...soft, marginTop: 16 }}>{t("billing.history", { count: versions.length - 1 })}</p>}
          </>
        )}
      </section>
    </div>
  );
}
