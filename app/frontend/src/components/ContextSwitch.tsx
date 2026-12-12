import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Role, useAuth } from "../lib/auth";

// Lets a user with several AMAPs or roles choose which one to act in (SRS FR-02, FR-03).
// With a single AMAP and role it is just the role chip.
export default function ContextSwitch() {
  const { user, switchContext } = useAuth();
  const { t } = useTranslation();
  const navigate = useNavigate();
  if (!user) return null;

  const options = user.memberships.flatMap((m) =>
    m.roles.map((role) => ({
      value: `${m.amap_id}|${role}`,
      label: `${m.amap_name || m.amap_id} · ${t(`roles.${role}`)}`,
    })),
  );
  const current = `${user.amap_id}|${user.role}`;
  const single = user.memberships.length === 1 ? user.memberships[0] : null;

  if (options.length <= 1) {
    return <span className="chip">{user.role ? t(`roles.${user.role}`) : t("context.none")}</span>;
  }

  return (
    <select
      className="chip context-switch"
      aria-label={t("context.label")}
      value={current}
      onChange={async (e) => {
        const [amap_id, role] = e.target.value.split("|");
        await switchContext(amap_id, role as Role);
        navigate("/"); // the screens of the previous role may not exist in the new one
      }}
    >
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {single ? t(`roles.${o.value.split("|")[1]}`) : o.label}
        </option>
      ))}
    </select>
  );
}
