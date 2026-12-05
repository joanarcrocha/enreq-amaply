import type { Role } from "./auth";

// One entry per user story. To implement a story, replace its placeholder page
// in App.tsx with the real page; the navigation, route and card come from here.
export interface ModuleDef {
  key: string; // also the i18n key under "modules.<key>"
  path: string;
  story: string;
  roles: Role[];
  owner: string;
}

export const MODULES: ModuleDef[] = [
  { key: "catalogue", path: "/catalogue", story: "US1", roles: ["producer"], owner: "Bendik" },
  { key: "periods", path: "/periods", story: "US2", roles: ["coordinator"], owner: "Rodrigo" },
  { key: "offers", path: "/offers", story: "US3", roles: ["producer"], owner: "Joana" },
  { key: "subscriptions", path: "/subscriptions", story: "US4", roles: ["coproducer"], owner: "Rodrigo" },
  { key: "billing", path: "/billing", story: "US5", roles: ["coordinator"], owner: "Rodrigo" },
  { key: "deliveries", path: "/deliveries", story: "US6", roles: ["producer"], owner: "Bendik" },
  { key: "kpis", path: "/kpis", story: "US7", roles: ["coordinator"], owner: "Bendik" },
];
