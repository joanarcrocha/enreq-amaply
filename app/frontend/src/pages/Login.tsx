import { FormEvent, useState } from "react";
import { motion } from "framer-motion";
import { useTranslation } from "react-i18next";
import Background from "../components/Background";
import LanguageSwitch from "../components/LanguageSwitch";
import Logo from "../components/Logo";
import { useAuth } from "../lib/auth";

// Development accounts created by `python -m amaply_api.seed`. Remove this block before a real deployment.
const DEMO = [
  { label: "coordinator", email: "coordinator@example.com" },
  { label: "producer", email: "producer@example.com" },
  { label: "coproducer", email: "coproducer@example.com" },
];

export default function Login() {
  const { t } = useTranslation();
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(false);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(false);
    try {
      await login(email, password);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <Background />
      <div className="login-wrap">
        <motion.div
          className="login-card glass"
          initial={{ opacity: 0, y: 30, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ type: "spring", stiffness: 220, damping: 22 }}
        >
          <motion.div initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ delay: 0.15, type: "spring" }}>
            <Logo />
          </motion.div>
          <h1>{t("login.title")}</h1>
          <p className="sub">{t("login.subtitle")}</p>
          <form onSubmit={submit}>
            <label className="field">
              {t("login.email")}
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" required />
            </label>
            <label className="field">
              {t("login.password")}
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required />
            </label>
            {error && <motion.p className="error" initial={{ x: -8 }} animate={{ x: 0 }}>{t("login.error")}</motion.p>}
            <button className="btn" disabled={busy}>{t("login.submit")}</button>
          </form>
          <div className="demo">
            <span>{t("login.demo")}:</span>
            {DEMO.map((d) => (
              <button key={d.label} type="button" className="btn btn-ghost" onClick={() => { setEmail(d.email); setPassword("amaply123"); }}>
                {t(`roles.${d.label}`)}
              </button>
            ))}
            <LanguageSwitch />
          </div>
        </motion.div>
      </div>
    </>
  );
}
