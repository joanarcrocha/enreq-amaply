import { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useTranslation } from "react-i18next";
import { api } from "../lib/api";

interface Notification {
  id: string;
  message_key: string;
  params: Record<string, unknown>;
  read: boolean;
}

// In-app notifications (decided for the demo). Polls every 15 s; no push needed.
export default function NotificationBell() {
  const { t } = useTranslation();
  const [items, setItems] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);

  const load = useCallback(() => {
    api<Notification[]>("/notifications").then(setItems).catch(() => {});
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, 15000);
    return () => clearInterval(id);
  }, [load]);

  const unread = items.filter((n) => !n.read).length;

  const read = async (n: Notification) => {
    if (!n.read) {
      await api(`/notifications/${n.id}/read`, { method: "POST" });
      load();
    }
  };

  return (
    <div className="bell">
      <button className="btn btn-ghost" onClick={() => setOpen((o) => !o)} aria-label={t("notifications.title")}>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.7 21a2 2 0 0 1-3.4 0" />
        </svg>
        {unread > 0 && <span className="dot">{unread}</span>}
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            className="popover glass"
            initial={{ opacity: 0, y: -8, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.97 }}
            transition={{ type: "spring", stiffness: 380, damping: 28 }}
          >
            <h4>{t("notifications.title")}</h4>
            {items.length === 0 && <div className="none">{t("notifications.none")}</div>}
            {items.map((n) => (
              <div key={n.id} className={`item ${n.read ? "" : "unread"}`} onClick={() => read(n)}>
                {t(`notifications.${n.message_key}`, n.params as Record<string, string>)}
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
