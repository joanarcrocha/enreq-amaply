import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./en.json";
import pt from "./pt.json";

// English is the reference language; Portuguese is the translation (decided in the
// planning meeting of 3 December 2026). The choice is remembered in the browser.
i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, pt: { translation: pt } },
  lng: localStorage.getItem("amaply.lang") ?? "en",
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

i18n.on("languageChanged", (lng) => {
  localStorage.setItem("amaply.lang", lng);
  document.documentElement.lang = lng;
});

export default i18n;
