import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";
import styles from "./HomePage.module.css";

const ALGO_INFO = [
  { id: "bfs",         label: "BFS",          tag: "Uninformed", desc: "Complete & optimal. Exponential memory. Best for tiny instances.", color: "#4f9eff" },
  { id: "dfs",         label: "DFS",          tag: "Uninformed", desc: "Memory-efficient. Not complete or optimal. Baseline only.",       color: "#7c5cfc" },
  { id: "astar",       label: "A* Search",    tag: "Informed",   desc: "Optimal + complete for medium instances. PRIMARY algorithm.",     color: "#22c55e" },
  { id: "hillclimbing",label: "Hill Climbing", tag: "Heuristic",  desc: "Very fast, random-restart. May get trapped in local optima.",    color: "#f59e0b" },
  { id: "genetic",     label: "Genetic Algorithm", tag: "Meta-heuristic", desc: "Near-optimal at scale. Best for large instances (40+ courses).", color: "#ef4444" },
];

export default function HomePage() {
  const navigate = useNavigate();
  const [health, setHealth] = useState(null);
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/health").then(r => setHealth(r.data)).catch(() => setHealth({ status: "error" }));
    api.get("/data").then(r => setData(r.data)).catch(() => {});
  }, []);

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>Course Timetabling Agent</h1>
          <span className={`${styles.statusDot} ${health?.status === "ok" ? styles.online : styles.offline}`}>
            {health?.status === "ok" ? "● Backend online" : "● Backend offline"}
          </span>
        </div>
        <p className={styles.subtitle}>
          An intelligent search-based framework — CSS 2203 · Manipal Institute of Technology
        </p>
        <div className={styles.teamRow}>
          {["Vemba Kumar R", "Krithi S Kulal", "Anusuya M", "Sri Sanjana Remala", "Anagha S Menon", "Tailam Praneeth"].map(n => (
            <span key={n} className={styles.memberChip}>{n}</span>
          ))}
        </div>
      </div>

      {data && (
        <div className={styles.statsRow}>
          {[
            { label: "Professors",  value: data.professors?.length },
            { label: "Subjects",    value: data.subjects?.length },
            { label: "Sections",    value: data.sections?.length },
            { label: "Rooms",       value: data.rooms?.length },
            { label: "Time Slots",  value: data.slots?.length },
          ].map(s => (
            <div key={s.label} className={styles.statCard}>
              <div className={styles.statValue}>{s.value ?? "—"}</div>
              <div className={styles.statLabel}>{s.label}</div>
            </div>
          ))}
        </div>
      )}

      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>Two-Stage Architecture</h2>
        <div className={styles.stagesRow}>
          <div className={styles.stage}>
            <div className={styles.stageBadge} style={{ background: "#1a2d4a", color: "#4f9eff" }}>Stage 1</div>
            <h3 className={styles.stageTitle}>Faculty–Subject Allocation</h3>
            <p className={styles.stageDesc}>
              Greedy seniority-based algorithm assigns professors to subjects based on preferences and workload caps.
            </p>
            <ol className={styles.stageSteps}>
              <li>Sort professors by seniority (descending)</li>
              <li>Each professor claims preferred subjects</li>
              <li>Remaining subjects distributed by capacity</li>
              <li>Output: prof_subject_map</li>
            </ol>
            <button className={styles.stageBtn} onClick={() => navigate("/allocate")}>
              Run Allocation →
            </button>
          </div>
          <div className={styles.stageArrow}>⟶</div>
          <div className={styles.stage}>
            <div className={styles.stageBadge} style={{ background: "#1a3a2a", color: "#22c55e" }}>Stage 2</div>
            <h3 className={styles.stageTitle}>Timetable Generation</h3>
            <p className={styles.stageDesc}>
              State-space search using your chosen algorithm assigns (section, slot) → (subject, prof) while satisfying all hard constraints.
            </p>
            <ol className={styles.stageSteps}>
              <li>Input allocation + sections + slots</li>
              <li>Select search algorithm</li>
              <li>Assign & validate hard constraints</li>
              <li>Score soft constraints</li>
            </ol>
            <button className={styles.stageBtn} onClick={() => navigate("/generate")}>
              Generate Timetable →
            </button>
          </div>
        </div>
      </div>

      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>5 Search Algorithms Implemented</h2>
        <div className={styles.algoGrid}>
          {ALGO_INFO.map(a => (
            <div key={a.id} className={styles.algoCard} style={{ borderLeftColor: a.color }}>
              <div className={styles.algoHeader}>
                <span className={styles.algoLabel}>{a.label}</span>
                <span className={styles.algoTag} style={{ color: a.color }}>{a.tag}</span>
              </div>
              <p className={styles.algoDesc}>{a.desc}</p>
            </div>
          ))}
        </div>
      </div>

      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>Hard Constraints</h2>
        <div className={styles.constraintGrid}>
          {[
            "HC1 — No two sections share the same room at the same time slot",
            "HC2 — No professor teaches two sections in the same time slot",
            "HC3 — Room capacity must not be exceeded by course enrolment",
            "HC4 — Prerequisite ordering respected across time slots",
          ].map(c => (
            <div key={c} className={styles.constraintCard}>
              <span className={styles.checkIcon}>✓</span>
              <span>{c}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
