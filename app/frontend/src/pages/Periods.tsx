import { FormEvent, useCallback, useEffect, useState } from "react";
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

export default function Periods() {
  const { t } = useTranslation();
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
    <div className="grid">
      <form className="glass" onSubmit={submit} noValidate>
        <h2>{t("periods.new")}</h2>

        <label>
          {t("periods.name")}
          <input className="field" value={name} onChange={(e) => setName(e.target.value)} />
        </label>

        <label>
          {t("periods.start")}
          <input className="field" type="date" value={start} onChange={(e) => setStart(e.target.value)} />
        </label>

        <label>
          {t("periods.end")}
          <input className="field" type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
        </label>

        <label>
          {t("periods.delivery_dates")}
          <div style={{ display: "flex", gap: 8 }}>
            <input className="field" type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)} />
            <button type="button" className="btn" onClick={addDate}>
              {t("periods.add_date")}
            </button>
          </div>
        </label>

        <div style={{ display: "flex", gap: 6, flexWrap: "wrap", margin: "8px 0" }}>
          {dates.map((d) => (
            <span key={d} className="badge">
              {d}{" "}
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

        {error && <p role="alert">{error}</p>}
        {saved && <p role="status">{t("periods.saved")}</p>}

        <button className="btn" type="submit" disabled={busy}>
          {t("periods.create")}
        </button>
      </form>

      <section className="glass">
        <h2>{t("periods.list")}</h2>
        {loading ? (
          <p>{t("periods.loading")}</p>
        ) : periods.length === 0 ? (
          <p>{t("periods.empty")}</p>
        ) : (
          periods.map((p) => (
            <div key={p.id} className="tile">
              <strong>{p.name}</strong>
              <div>
                {p.start_date} → {p.end_date}
              </div>
              <div>
                {t("periods.deliveries", { count: p.delivery_dates.length })}: {p.delivery_dates.join(", ")}
              </div>
            </div>
          ))
        )}
      </section>
    </div>
  );
}
