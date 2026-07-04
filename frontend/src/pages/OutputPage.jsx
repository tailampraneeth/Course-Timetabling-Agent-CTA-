import React, { useState, useEffect } from "react";
import api from "../api";
import { useStore } from "../store";
import styles from "./OutputPage.module.css";

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"];
const PERIODS = [1, 2, 3, 4, 5, 6];

const SUBJECT_COLORS = [
  "#4f9eff", "#7c5cfc", "#22c55e", "#f59e0b", "#ef4444",
  "#06b6d4", "#f97316", "#a855f7", "#14b8a6", "#e11d48"
];

function getColor(subjectId, colorMap) {
  if (!colorMap[subjectId]) {
    const keys = Object.keys(colorMap);
    colorMap[subjectId] = SUBJECT_COLORS[keys.length % SUBJECT_COLORS.length];
  }
  return colorMap[subjectId];
}

function exportCSV(timetable) {
  const rows = [["Section", "Day", "Period", "Slot", "Subject", "Professor", "Room"]];
  for (const [section, entries] of Object.entries(timetable)) {
    for (const e of entries) {
      const [day, period] = e.slot.split("-");
      rows.push([section, day, period, e.slot, e.subject_name || e.subject, e.prof_name || e.prof, e.room]);
    }
  }
  const csv = rows.map(r => r.join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = "timetable.csv"; a.click();
}

export default function OutputPage() {
  const { result: storeResult } = useStore();
  const [result, setResult] = useState(storeResult);
  const [activeSection, setActiveSection] = useState(null);
  const colorMap = {};

  useEffect(() => {
    if (!result) {
      api.get("/results/latest").then(r => {
        if (r.data?.timetable) setResult(r.data);
      }).catch(() => {});
    }
  }, []);

  useEffect(() => {
    if (result?.timetable) {
      const sections = Object.keys(result.timetable);
      if (sections.length > 0) setActiveSection(sections[0]);
    }
  }, [result]);

  if (!result) {
    return (
      <div className={styles.empty}>
        <div className={styles.emptyIcon}>▦</div>
        <h2>No timetable generated yet</h2>
        <p>Go to Generate to run the algorithm.</p>
      </div>
    );
  }

  const { timetable, stats, soft_score, algorithm } = result;
  const sections = Object.keys(timetable);
  const sectionEntries = activeSection ? timetable[activeSection] : [];

  // Build grid: day × period
  const grid = {};
  DAYS.forEach(d => {
    grid[d] = {};
    PERIODS.forEach(p => { grid[d][p] = null; });
  });
  sectionEntries.forEach(e => {
    const [day, period] = e.slot.split("-");
    if (grid[day]) grid[day][parseInt(period)] = e;
  });

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>Generated Timetable</h1>
          <span className={styles.algoBadge}>{algorithm?.toUpperCase()}</span>
          <span className={`${styles.statusBadge} ${stats?.conflicts === 0 ? styles.ok : styles.warn}`}>
            {stats?.conflicts === 0 ? "✓ Conflict-free" : `⚠ ${stats?.conflicts} conflicts`}
          </span>
        </div>

        {/* Stats bar */}
        <div className={styles.statsBar}>
          {[
            { label: "Time",      value: `${stats?.time}s`, icon: "⏱" },
            { label: "Nodes",     value: stats?.nodes_expanded?.toLocaleString(), icon: "◈" },
            { label: "Conflicts", value: stats?.conflicts ?? "—", icon: "⚠" },
            { label: "Sections",  value: result?.sections_count, icon: "▦" },
            { label: "Gap score", value: soft_score?.gaps, icon: "◐" },
            { label: "Workload Δ", value: soft_score?.workload_variance, icon: "⊞" },
          ].map(s => (
            <div key={s.label} className={styles.statChip}>
              <span className={styles.statIcon}>{s.icon}</span>
              <span className={styles.statVal}>{s.value ?? "—"}</span>
              <span className={styles.statLbl}>{s.label}</span>
            </div>
          ))}
          <button className={styles.exportBtn} onClick={() => exportCSV(timetable)}>
            ↓ Export CSV
          </button>
        </div>
      </div>

      {/* Section tabs */}
      <div className={styles.tabs}>
        {sections.map(s => (
          <button
            key={s}
            className={`${styles.tab} ${activeSection === s ? styles.tabActive : ""}`}
            onClick={() => setActiveSection(s)}
          >
            {s}
          </button>
        ))}
      </div>

      {/* Timetable grid */}
      <div className={styles.gridWrapper}>
        <table className={styles.grid}>
          <thead>
            <tr>
              <th className={styles.periodHead}>Period</th>
              {DAYS.map(d => <th key={d} className={styles.dayHead}>{d}</th>)}
            </tr>
          </thead>
          <tbody>
            {PERIODS.map(p => (
              <tr key={p}>
                <td className={styles.periodCell}>{p}</td>
                {DAYS.map(d => {
                  const entry = grid[d]?.[p];
                  const color = entry ? getColor(entry.subject, colorMap) : null;
                  return (
                    <td key={d} className={styles.cell}>
                      {entry ? (
                        <div className={styles.cellContent} style={{ borderLeftColor: color }}>
                          <div className={styles.cellSubject} style={{ color }}>
                            {entry.subject}
                          </div>
                          <div className={styles.cellName}>
                            {(entry.subject_name || entry.subject).length > 20
                              ? (entry.subject_name || entry.subject).slice(0, 18) + "…"
                              : (entry.subject_name || entry.subject)}
                          </div>
                          <div className={styles.cellProf}>
                            {(entry.prof_name || entry.prof).split(" ").slice(-1)[0]}
                          </div>
                          <div className={styles.cellRoom}>{entry.room}</div>
                        </div>
                      ) : (
                        <div className={styles.emptyCell}>—</div>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Legend */}
      <div className={styles.legendSection}>
        <h3 className={styles.legendTitle}>Subject Legend</h3>
        <div className={styles.legendGrid}>
          {sectionEntries
            .filter((e, i, arr) => arr.findIndex(x => x.subject === e.subject) === i)
            .map(e => (
              <div key={e.subject} className={styles.legendItem}>
                <div className={styles.legendDot} style={{ background: getColor(e.subject, colorMap) }} />
                <span className={styles.legendCode}>{e.subject}</span>
                <span className={styles.legendName}>{e.subject_name || e.subject}</span>
              </div>
            ))}
        </div>
      </div>
    </div>
  );
}
