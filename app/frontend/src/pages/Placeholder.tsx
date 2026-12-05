import { useTranslation } from "react-i18next";
import type { ModuleDef } from "../lib/modules";

// Temporary screen for a story that is not built yet. Replace its route in App.tsx
// with the real page when the story is implemented.
export default function Placeholder({ module }: { module: ModuleDef }) {
  const { t } = useTranslation();
  return (
    <>
      <div className="hero">
        <h1>{t(`modules.${module.key}.title`)}</h1>
        <p>{t(`modules.${module.key}.text`)}</p>
      </div>
      <div className="placeholder glass">
        <div className="pulse" />
        <span className="badge">{module.story}</span>
        <h2 style={{ marginTop: 12 }}>{t("placeholder.title")}</h2>
        <p>{t("placeholder.text")}</p>
        <p>{t("placeholder.owner")}: <strong>{module.owner}</strong></p>
      </div>
    </>
  );
}
