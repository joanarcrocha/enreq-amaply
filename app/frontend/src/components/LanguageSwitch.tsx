import { useTranslation } from "react-i18next";

// The "translator": switches the whole interface between English and Portuguese.
export default function LanguageSwitch() {
  const { i18n, t } = useTranslation();
  const next = i18n.language === "en" ? "pt" : "en";
  return (
    <button className="btn btn-ghost" title={t("common.language")} onClick={() => i18n.changeLanguage(next)}>
      {next.toUpperCase()}
    </button>
  );
}
