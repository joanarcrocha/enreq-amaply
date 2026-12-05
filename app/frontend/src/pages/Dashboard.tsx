import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { useTranslation } from "react-i18next";
import { useAuth } from "../lib/auth";
import { MODULES } from "../lib/modules";

export default function Dashboard() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const mine = MODULES.filter((m) => user && m.roles.includes(user.role));

  return (
    <>
      <div className="hero">
        <h1>{t("dashboard.greeting", { name: user!.name.split(" ")[0] })}</h1>
        <p>{t("dashboard.subtitle")}</p>
      </div>
      <div className="grid">
        {mine.length === 0 && <p>{t("dashboard.empty")}</p>}
        {mine.map((m, i) => (
          <motion.div
            key={m.key}
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.08 * i, type: "spring", stiffness: 220, damping: 22 }}
          >
            <Link to={m.path} className="tile glass">
              <span className="badge">{m.story}</span>
              <h3>{t(`modules.${m.key}.title`)}</h3>
              <p>{t(`modules.${m.key}.text`)}</p>
            </Link>
          </motion.div>
        ))}
      </div>
    </>
  );
}
