
import { CSSProperties, FormEvent, useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";

// S1-US2: the AMAP coordinator defines a subscription period (start/end + delivery dates).
// The backend notifies the AMAP's producers automatically (shown by the NotificationBell).

interface Period {
  id: string;
  name: string;
  start_date: string; // ISO yyyy-mm-dd
  end_date: string;
  delivery_dates: string[];
}

// ISO dates compare correctly as strings.
function validate(name: string, start: string, end: string, dates: string[]): string | null {
  if (!name.trim()) return "name_required";
  if (!start || !end) return "dates_required";
  if (end <= start) return "end_before_start";
  if (dates.length === 0) return "no_delivery";
  if (dates.some((d) => d < start || d > end)) return "delivery_outside";
  return null;
}

const card: CSSProperties = { padding: 24, minWidth: 0 };
const heading: CSSProperties = { textAlign: "center", fontSize: "1.05rem", fontWeight: 600, letterSpacing: "normal", margin: "0 0 20px" };
const stack: CSSProperties = { display: "grid", gap: 16 };
const twoColumns: CSSProperties = { display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 14 };
const centered: CSSProperties = { display: "grid", justifyItems: "center", gap: 10 };
const chips: CSSProperties = { display: "flex", gap: 6, flexWrap: "wrap", justifyContent: "center" };
const buttons: CSSProperties = { display: "grid", gap: 8, justifyItems: "center" };
const buttonSize: CSSProperties = { minWidth: 200 };
const message: CSSProperties = { margin: 0, padding: "12px 16px", borderRadius: 14, fontSize: "0.9rem", fontWeight: 500, textAlign: "center" };
const item: CSSProperties = {
  padding: "14px 16px", borderRadius: 14, background: "rgba(255, 255, 255, 0.7)",
  border: "1px solid var(--line)", display: "grid", gap: 6,
};

export default function Periods() {
  const { t, i18n } = useTranslation();
  const [periods, setPeriods] = useState<Period[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [newDate, setNewDate] = useState("");
  const [dates, setDates] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  const day = (iso: string) =>
    new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso + "T12:00:00Z"));

  const load = useCallback(async () => {
    try {
      setPeriods(await api<Period[]>("/periods"));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : t("periods.errors.generic"));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    load();
  }, [load]);

  function addDate() {
    if (!newDate) return;
    setSaved(false);
    if (dates.includes(newDate)) {
      setError(t("periods.errors.duplicate_delivery"));
      return;
    }
    setError(null);
    setDates([...dates, newDate].sort());
    setNewDate("");
  }

  async function submit(ev: FormEvent) {
    ev.preventDefault();
    setSaved(false);
    const key = validate(name, start, end, dates);
    if (key) {
      setError(t(`periods.errors.${key}`));
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await api<Period>("/periods", {
        method: "POST",
        body: JSON.stringify({
          name: name.trim(),
          start_date: start,
          end_date: end,
          delivery_dates: dates,
        }),
      });
      setName("");
      setStart("");
      setEnd("");
      setDates([]);
      setSaved(true);
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : t("periods.errors.generic"));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 18, alignItems: "start" }}>
      <form className="glass" style={card} onSubmit={submit} noValidate>
        <h2 style={heading}>{t("periods.new")}</h2>
        <div style={stack}>
          <label className="field">
            {t("periods.name")}
            <input value={name} onChange={(e) => setName(e.target.value)} />
          </label>

          <div style={twoColumns}>
            <label className="field">
              {t("periods.start")}
              <input type="date" value={start} onChange={(e) => setStart(e.target.value)} />
            </label>
            <label className="field">
              {t("periods.end")}
              <input type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
            </label>
          </div>

          <div style={centered}>
            <label className="field" style={{ width: "100%", textAlign: "center", justifyItems: "center" }}>
              {t("periods.delivery_dates")}
              <input
                type="date" style={{ width: "min(100%, 260px)" }}
                value={newDate} onChange={(e) => setNewDate(e.target.value)}
              />
            </label>
            {dates.length > 0 && (
              <div style={chips}>
                {dates.map((d) => (
                  <span key={d} className="badge">
                    {day(d)}{" "}
                    <button
                      type="button"
                      aria-label={t("periods.remove_date")}
                      onClick={() => setDates(dates.filter((x) => x !== d))}
                      style={{ background: "none", border: 0, cursor: "pointer" }}
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>

          {error && (
            <p role="alert" style={{ ...message, background: "#fff0ec", color: "#b42318" }}>{error}</p>
          )}
          {saved && (
            <p role="status" style={{ ...message, background: "var(--grad-soft)", color: "var(--g-700)" }}>
              {t("periods.saved")}
            </p>
          )}

          <div style={buttons}>
            <button type="button" className="btn" style={buttonSize} onClick={addDate} disabled={!newDate}>
              {t("periods.add_date")}
            </button>
            <button className="btn" style={buttonSize} type="submit" disabled={busy}>
              {t("periods.create")}
            </button>
          </div>
        </div>
      </form>

      <section className="glass" style={card}>
        <h2 style={heading}>{t("periods.list")}</h2>
        {loading ? (
          <p style={{ textAlign: "center" }}>{t("periods.loading")}</p>
        ) : periods.length === 0 ? (
          <p style={{ textAlign: "center" }}>{t("periods.empty")}</p>
        ) : (
          <div style={stack}>
            {periods.map((p) => (
              <div key={p.id} style={item}>
                <strong>{p.name}</strong>
                <span style={{ color: "var(--ink-soft)" }}>
                  {day(p.start_date)} → {day(p.end_date)}
                </span>
                <span style={{ fontSize: "0.85rem", color: "var(--ink-soft)" }}>
                  {t("periods.deliveries", { count: p.delivery_dates.length })}
                </span>
                <div style={{ ...chips, justifyContent: "flex-start" }}>
                  {p.delivery_dates.map((d) => (
                    <span key={d} className="badge">{day(d)}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
