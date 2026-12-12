import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { useAuth } from "./lib/auth";
import { MODULES } from "./lib/modules";
import Dashboard from "./pages/Dashboard";
import Login from "./pages/Login";
import Placeholder from "./pages/Placeholder";
import Catalogue from "./pages/Catalogue";
import Deliveries from "./pages/Deliveries";
import Periods from "./pages/Periods";
import Subscriptions from "./pages/Subscriptions";
import Billing from "./pages/Billing";
import Offers from "./pages/Offers";
import Kpis from "./pages/Kpis";

export default function App() {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Login />;

  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Dashboard />} />
        {/* One route per story. Swap <Placeholder> for the real page of the story.
            A role can only open the screens of its own stories. */}
        {MODULES.filter((m) => m.roles.includes(user.role)).map((m) => (
          <Route key={m.key} path={m.path} element={m.key === "catalogue" ? <Catalogue /> : m.key === "deliveries" ? <Deliveries /> : m.key === "periods" ? <Periods /> : m.key === "subscriptions" ? <Subscriptions /> : m.key === "billing" ? <Billing /> : m.key === "offers" ? <Offers /> : m.key === "kpis" ? <Kpis /> : <Placeholder module={m} />} />
        ))}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
