import React from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import HomePage from "./pages/HomePage";
import AllocationPage from "./pages/AllocationPage";
import GeneratePage from "./pages/GeneratePage";
import OutputPage from "./pages/OutputPage";
import ComparePage from "./pages/ComparePage";
import styles from "./App.module.css";

export default function App() {
  return (
    <BrowserRouter>
      <div className={styles.shell}>
        <nav className={styles.sidebar}>
          <div className={styles.logo}>
            <span className={styles.logoIcon}>⬡</span>
            <span className={styles.logoText}>CTA</span>
          </div>
          <div className={styles.nav}>
            {[
              { to: "/", label: "Overview", icon: "◈" },
              { to: "/allocate", label: "Allocate", icon: "◎" },
              { to: "/generate", label: "Generate", icon: "◆" },
              { to: "/output", label: "Timetable", icon: "▦" },
              { to: "/compare", label: "Compare", icon: "◑" },
            ].map(({ to, label, icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) =>
                  `${styles.navItem} ${isActive ? styles.active : ""}`
                }
              >
                <span className={styles.navIcon}>{icon}</span>
                <span className={styles.navLabel}>{label}</span>
              </NavLink>
            ))}
          </div>
          <div className={styles.sidebarFooter}>
            <div className={styles.teamBadge}>Proxy Engineers</div>
            <div className={styles.courseBadge}>CSS 2203 · AI</div>
          </div>
        </nav>
        <main className={styles.main}>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/allocate" element={<AllocationPage />} />
            <Route path="/generate" element={<GeneratePage />} />
            <Route path="/output" element={<OutputPage />} />
            <Route path="/compare" element={<ComparePage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
