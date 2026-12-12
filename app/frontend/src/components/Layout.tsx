import { NavLink, Outlet, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { useTranslation } from "react-i18next";
import { useAuth } from "../lib/auth";
import { MODULES } from "../lib/modules";
import Background from "./Background";
import ContextSwitch from "./ContextSwitch";
import LanguageSwitch from "./LanguageSwitch";
import Logo from "./Logo";
import NotificationBell from "./NotificationBell";

export default function Layout() {
  const { user, logout } = useAuth();
  const { t } = useTranslation();
  const location = useLocation();
  const mine = MODULES.filter((m) => user && m.roles.includes(user.role));

  return (
    <>
      <Background />
      <motion.header
        className="topbar glass"
        initial={{ y: -30, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ type: "spring", stiffness: 260, damping: 26 }}
      >
        <NavLink to="/" aria-label="amaply"><Logo /></NavLink>
        <nav className="nav">
          {mine.map((m) => (
            <NavLink key={m.key} to={m.path} className={({ isActive }) => (isActive ? "active" : "")}>
              {t(`modules.${m.key}.title`)}
            </NavLink>
          ))}
        </nav>
        <div className="tools">
          <NotificationBell />
          <LanguageSwitch />
          <ContextSwitch />
          <button className="btn btn-ghost" onClick={logout}>{t("common.logout")}</button>
        </div>
      </motion.header>
      <main className="page">
        {/* Each route fades and slides in; keep this wrapper so every story gets the animation. */}
        <AnimatePresence mode="wait">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
          >
            <Outlet />
          </motion.div>
        </AnimatePresence>
      </main>
    </>
  );
}
