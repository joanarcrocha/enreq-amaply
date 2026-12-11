import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, ApiError } from "../lib/api";
import { Product, ProductInput, Unit, UNITS } from "../lib/catalogue";

const empty = (): ProductInput => ({ kind: "simple", name: "", description: "", image_path: "",
  delivery_unit: "unit", reference_price: { amount: "", currency: "EUR" }, components: [] });

export default function Catalogue() {
  const { t, i18n } = useTranslation();
  const [products, setProducts] = useState<Product[]>([]);
  const [form, setForm] = useState<ProductInput>(empty);
  const [editing, setEditing] = useState<Product | null>(null);
  const [visible, setVisible] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const message = (e: unknown) => e instanceof ApiError && typeof e.message === "string"
    && ["invalid_image", "image_too_large", "invalid_component", "component_in_use", "stale_product"].includes(e.message)
    ? e.message : "request_failed";
  const load = async () => {
    setLoading(true);
    try { setProducts((await api<{ items: Product[] }>("/catalogue")).items); }
    catch (e) { setError(message(e)); }
    finally { setLoading(false); }
  };
  useEffect(() => { void load(); }, []);
  const start = (product?: Product) => {
    setEditing(product ?? null);
    setForm(product ? { kind: product.kind, name: product.name, description: product.description,
      image_path: product.image_path, delivery_unit: product.delivery_unit,
      reference_price: { ...product.reference_price }, components: product.components.map(c => ({ ...c })) } : empty());
    setError(""); setNotice(""); setVisible(true);
  };
  const upload = async (file?: File) => {
    if (!file) return;
    if (file.size > 5 * 1024 * 1024) { setError("image_too_large"); return; }
    setUploading(true); setError("");
    try {
      const result = await api<{ image_path: string }>("/catalogue/images", {
        method: "POST", body: file, headers: { "Content-Type": file.type || "application/octet-stream" }
      });
      setForm(f => ({ ...f, image_path: result.image_path }));
    } catch (e) { setError(message(e)); }
    finally { setUploading(false); }
  };
  const save = async (event: FormEvent) => {
    event.preventDefault();
    if (!form.image_path) { setError("invalid_image"); return; }
    setBusy(true); setError(""); setNotice("");
    try {
      const saved = await api<Product>(editing ? `/catalogue/${editing.id}` : "/catalogue", {
        method: editing ? "PATCH" : "POST",
        body: JSON.stringify({ ...form, ...(editing ? { expected_version: editing.version } : {}) })
      });
      setProducts(items => [...items.filter(p => p.id !== saved.id), saved].sort((a,b) => a.name.localeCompare(b.name)));
      setVisible(false); setEditing(null); setForm(empty()); setNotice("saved");
    } catch (e) { setError(message(e)); }
    finally { setBusy(false); }
  };
  const money = (p: Product) => new Intl.NumberFormat(i18n.language, { style: "currency", currency: p.reference_price.currency }).format(Number(p.reference_price.amount));
  return <>
    <div className="hero catalogue-heading"><div><h1>{t("modules.catalogue.title")}</h1><p>{t("catalogue.subtitle")}</p></div>
      <div className="catalogue-actions"><button className="btn btn-ghost" disabled={visible || loading} onClick={() => { setError(""); void load(); }}>{t("catalogue.refresh")}</button>
      <button className="btn" onClick={() => start()} disabled={busy || uploading || visible}>{t("catalogue.add")}</button></div></div>
    {error && <div role="alert" className="catalogue-alert error">{t(`catalogue.errors.${error}`)}</div>}
    {notice && <p role="status">{t(`catalogue.${notice}`)}</p>}
    {visible && <section className="glass catalogue-editor" aria-labelledby="catalogue-editor-title">
      <h2 id="catalogue-editor-title">{t(editing ? "catalogue.edit" : "catalogue.add")}</h2>
      <form onSubmit={save}>
        <fieldset disabled={busy || uploading} className="catalogue-fields">
          <label className="field">{t("catalogue.name")}<input autoFocus required maxLength={120} value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} /></label>
          <label className="field">{t("catalogue.kind")}<select aria-label={t("catalogue.kind")} value={form.kind} onChange={e => setForm({ ...form, kind: e.target.value as ProductInput["kind"], components: [] })}>
            <option value="simple">{t("catalogue.simple")}</option><option value="composite">{t("catalogue.composite")}</option></select></label>
          <label className="field catalogue-wide">{t("catalogue.description")}<textarea required maxLength={1000} rows={3} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} /></label>
          <label className="field">{t("catalogue.price")}<input required type="number" min="0" max="9999999999.99" step="0.01" value={form.reference_price.amount} onChange={e => setForm({ ...form, reference_price: { amount: e.target.value, currency: "EUR" } })} /></label>
          <label className="field">{t("catalogue.unit")}<select aria-label={t("catalogue.unit")} value={form.delivery_unit} onChange={e => setForm({ ...form, delivery_unit: e.target.value as Unit })}>
            {UNITS.map(u => <option key={u} value={u}>{t(`catalogue.units.${u}`)}</option>)}</select></label>
          <label className="field catalogue-wide">{t("catalogue.photo")}<input type="file" accept="image/jpeg,image/png,image/webp" onChange={e => { void upload(e.target.files?.[0]); e.target.value = ""; }} /><small>{t("catalogue.photoHint")}</small></label>
          {form.image_path && <img className="catalogue-preview" src={form.image_path} alt={form.name || t("catalogue.photo")} />}
          {form.kind === "composite" && <div className="catalogue-wide"><h3>{t("catalogue.components")}</h3><p>{t("catalogue.compositionHint")}</p>
            {products.filter(p => p.kind === "simple" && p.id !== editing?.id).length === 0 && <p>{t("catalogue.noComponents")}</p>}
            {products.filter(p => p.kind === "simple" && p.id !== editing?.id).map(p => {
              const component = form.components.find(c => c.product_id === p.id);
              return <div key={p.id} className="catalogue-component"><label><input type="checkbox" checked={!!component} onChange={e => setForm({ ...form, components: e.target.checked
                ? [...form.components, { product_id: p.id, quantity: null, unit: p.delivery_unit }]
                : form.components.filter(c => c.product_id !== p.id) })} /> {p.name}</label>
                {component && <label className="field">{t("catalogue.quantity")} ({t(`catalogue.units.${p.delivery_unit}`)})<input type="number" min="0.001" max="999999999.999" step="0.001" value={component.quantity ?? ""} placeholder={t("catalogue.variable")} onChange={e => setForm({ ...form, components: form.components.map(c => c.product_id === p.id ? { ...c, quantity: e.target.value || null } : c) })} /></label>}</div>;
            })}</div>}
          <div className="catalogue-actions catalogue-wide"><button className="btn" type="submit">{t("catalogue.save")}</button><button type="button" className="btn btn-ghost" onClick={() => { setVisible(false); setError(""); }}>{t("catalogue.cancel")}</button></div>
        </fieldset>
        {(busy || uploading) && <p role="status">{t(uploading ? "catalogue.uploading" : "catalogue.saving")}</p>}
      </form>
    </section>}
    {loading ? <p role="status">{t("catalogue.loading")}</p> : products.length === 0 ? <div className="glass catalogue-editor"><p>{t("catalogue.empty")}</p><button className="btn btn-ghost" onClick={() => void load()}>{t("catalogue.refresh")}</button></div> :
      <div className="grid">{products.map(p => <article key={p.id} className="glass catalogue-card"><img src={p.image_path} alt={p.name} /><div>
        <span className="badge">{t(`catalogue.${p.kind}`)}</span><h2>{p.name}</h2><p>{p.description}</p>
        <strong>{money(p)} / {t(`catalogue.units.${p.delivery_unit}`)}</strong>
        {p.kind === "composite" && <ul>{p.components.map(c => <li key={c.product_id}>{products.find(x => x.id === c.product_id)?.name ?? c.product_id} — {c.quantity === null ? t("catalogue.variable") : `${new Intl.NumberFormat(i18n.language).format(Number(c.quantity))} ${t(`catalogue.units.${c.unit}`)}`}</li>)}</ul>}
        <button className="btn btn-ghost" disabled={visible || busy || uploading} onClick={() => start(p)}>{t("catalogue.edit")}</button>
      </div></article>)}</div>}
  </>;
}
