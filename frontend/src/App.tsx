import { Route, Routes } from "react-router-dom";
import { Radar, Activity, ServerCog, Sigma } from "lucide-react";

import HeaderBar from "./components/HeaderBar";
import RankedPage from "./pages/RankedPage";
import NewestPage from "./pages/NewestPage";
import PipelinePage from "./pages/PipelinePage";
import ModelPage from "./pages/ModelPage";
import TrendDetailPage from "./pages/TrendDetailPage";
import UnsubscribePage from "./pages/UnsubscribePage";
import { NavLink } from "react-router-dom";

const NAV_TABS = [
  { to: "/", label: "01 // RANKED RADAR", icon: Radar, testId: "nav-tab-ranked" },
  { to: "/newest", label: "02 // NEWEST SIGNALS", icon: Activity, testId: "nav-tab-newest" },
  { to: "/pipeline", label: "03 // PIPELINE & SOURCES", icon: ServerCog, testId: "nav-tab-pipeline" },
  { to: "/model", label: "04 // SCORING MODEL", icon: Sigma, testId: "nav-tab-model" },
];

export default function App() {
  return (
    <div className="min-h-screen bg-page text-ink">
      <HeaderBar />
      <nav
        aria-label="Primary"
        className="sticky top-[64px] z-30 border-b border-line bg-page/90 backdrop-blur-xl"
      >
        <div className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-4 sm:px-6">
          {NAV_TABS.map(({ to, label, icon: Icon, testId }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              data-testid={testId}
              className={({ isActive }) =>
                `flex items-center gap-2 whitespace-nowrap border-b-2 px-3 py-2.5 font-mono text-[11px] tracking-[0.18em] transition-colors ${
                  isActive
                    ? "border-accent text-accent"
                    : "border-transparent text-ink-dim hover:text-ink"
                }`
              }
            >
              <Icon size={13} aria-hidden />
              {label}
            </NavLink>
          ))}
        </div>
      </nav>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        <Routes>
          <Route path="/" element={<RankedPage />} />
          <Route path="/newest" element={<NewestPage />} />
          <Route path="/pipeline" element={<PipelinePage />} />
          <Route path="/model" element={<ModelPage />} />
          <Route path="/trends/:id" element={<TrendDetailPage />} />
          <Route path="/unsubscribe" element={<UnsubscribePage />} />
          <Route path="*" element={<RankedPage />} />
        </Routes>
      </main>

      <footer className="border-t border-line py-6">
        <p className="mx-auto max-w-7xl px-4 font-mono text-[11px] tracking-[0.18em] text-ink-dim sm:px-6">
          PULSEVECTOR // PUBLIC AI &amp; TECH SIGNALS RADAR — NO LOGIN REQUIRED — DATA FROM PUBLIC
          SOURCES, RANKED BY EARLINESS + MOMENTUM
        </p>
      </footer>
    </div>
  );
}
