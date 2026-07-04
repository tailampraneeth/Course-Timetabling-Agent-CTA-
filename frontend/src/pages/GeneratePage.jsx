import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";
import { useStore } from "../store";
import styles from "./GeneratePage.module.css";

const ALGOS = [
  { id: "astar", label: "A* Search", tag: "RECOMMENDED", color: "#22c55e", desc: "Optimal, conflict-free. Best for medium instances." },
  { id: "genetic", label: "Genetic Algorithm", tag: "LARGE SCALE", color: "#f59e0b", desc: "Near-optimal, scalable. Best for 30+ courses." },
  { id: "hillclimbing", label: "Hill Climbing", tag: "FAST", color: "#4f9eff", desc: "Very fast, may have residual soft-constraint violations." },
  { id: "bfs", label: "BFS", tag: "BASELINE", color: "#7c5cfc", desc: "Complete & optimal but impractical beyond very small instances." },
  { id: "dfs", label: "DFS", tag: "BASELINE", color: "#6b7a9a", desc: "Memory-efficient baseline. Works for small to medium instances." },
];

export default function GeneratePage() {
  const navigate = useNavigate();
  const { allocation, selectedAlgo, setSelectedAlgo, setResult } = useStore();
  const [sections, setSections] = useState([]);
  const [selectedSections, setSelectedSections] = useState([]);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.get("/sections").then(r => {
      setSections(r.data);
      setSelectedSections(r.data.map(s => s.id));
    });
  }, []);

  function toggleSection(id) {
    setSelectedSections(prev =>
      prev.includes(id) ? prev.filter(s => s !== id) : [...prev, id]
    );
  }

  function selectBranch(branch) {
    const ids = sections.filter(s => s.branch === branch).map(s => s.id);
    const allSelected = ids.every(id => selectedSections.includes(id));
    if (allSelected) {
      setSelectedSections(prev => prev.filter(id => !ids.includes(id)));
    } else {
      setSelectedSections(prev => [...new Set([...prev, ...ids])]);
    }
  }

  async function handleGenerate() {
    if (selectedSections.length === 0) {
      setError("Please select at least one section.");
      return;
    }
    setError(null);
    setLoading(true);
    setProgress(10);

    try {
      // Stage 1: allocate if not done
      let profSubjectMap = allocation?.prof_subject_map;
      if (!profSubjectMap) {
        const allocRes = await api.post("/professors/allocate");
        profSubjectMap = allocRes.data.prof_subject_map;
      }
      setProgress(30);

      // Stage 2: generate
      const res = await api.post("/generate", {
        algorithm: selectedAlgo,
        sections: selectedSections,
        prof_subject_map: profSubjectMap,
      });
      setProgress(90);
      setResult(res.data);
      navigate("/output");
    } catch (e) {
      setError(e.response?.data?.error || e.message || "Generation failed");
    } finally {
      setLoading(false);
      setProgress(0);
    }
  }

  const branches = [...new Set(sections.map(s => s.branch))];

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <h1 className={styles.title}>Stage 2 — Generate Timetable</h1>
        <p className={styles.desc}>Select an algorithm and the sections to schedule, then hit Generate.</p>
      </div>

      {!allocation && (
        <div className={styles.notice}>
          ⚠ No allocation found. The system will auto-run Stage 1 allocation before generating.
        </div>
      )}

      {/* Algorithm selector */}
      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>1. Choose Search Algorithm</h2>
        <div className={styles.algoGrid}>
          {ALGOS.map(a => (
            <div
              key={a.id}
              className={`${styles.algoCard} ${selectedAlgo === a.id ? styles.algoSelected : ""}`}
              style={selectedAlgo === a.id ? { borderColor: a.color } : {}}
              onClick={() => setSelectedAlgo(a.id)}
            >
              <div className={styles.algoHeader}>
                <span className={styles.algoLabel}>{a.label}</span>
                <span className={styles.algoTag} style={{ color: a.color }}>{a.tag}</span>
              </div>
              <p className={styles.algoDesc}>{a.desc}</p>
              {selectedAlgo === a.id && (
                <div className={styles.selectedIndicator} style={{ background: a.color }} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Section selector */}
      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>
          2. Select Sections
          <span className={styles.selCount}>{selectedSections.length}/{sections.length} selected</span>
        </h2>
        <div className={styles.branchFilters}>
          {branches.map(b => (
            <button key={b} className={styles.branchBtn} onClick={() => selectBranch(b)}>
              {b}
            </button>
          ))}
          <button className={styles.branchBtn} onClick={() => setSelectedSections(sections.map(s => s.id))}>All</button>
          <button className={styles.branchBtn} onClick={() => setSelectedSections([])}>None</button>
        </div>
        <div className={styles.sectionGrid}>
          {sections.map(s => (
            <div
              key={s.id}
              className={`${styles.sectionCard} ${selectedSections.includes(s.id) ? styles.sectionSelected : ""}`}
              onClick={() => toggleSection(s.id)}
            >
              <div className={styles.sectionId}>{s.id}</div>
              <div className={styles.sectionBranch}>{s.branch}</div>
              <div className={styles.sectionSubjects}>{s.subjects.length} subjects</div>
            </div>
          ))}
        </div>
      </div>

      {error && <div className={styles.error}>{error}</div>}

      {loading && (
        <div className={styles.progressBar}>
          <div className={styles.progressFill} style={{ width: `${progress}%` }} />
        </div>
      )}

      <button
        className={styles.generateBtn}
        onClick={handleGenerate}
        disabled={loading}
      >
        {loading ? `Running ${selectedAlgo.toUpperCase()}…` : "🚀 Generate Timetable"}
      </button>
    </div>
  );
}
