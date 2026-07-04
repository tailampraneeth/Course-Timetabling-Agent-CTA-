import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";
import { useStore } from "../store";
import styles from "./AllocationPage.module.css";

export default function AllocationPage() {
  const navigate = useNavigate();
  const setAllocation = useStore(s => s.setAllocation);
  const [professors, setProfessors] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [allocation, setLocalAllocation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dataLoaded, setDataLoaded] = useState(false);

  useEffect(() => {
    Promise.all([api.get("/professors"), api.get("/subjects")])
      .then(([pr, sr]) => {
        setProfessors(pr.data);
        setSubjects(sr.data);
        setDataLoaded(true);
      });
  }, []);

  async function runAllocation() {
    setLoading(true);
    try {
      const res = await api.post("/professors/allocate", { professors, subjects });
      setLocalAllocation(res.data);
      setAllocation(res.data);
    } catch (e) {
      alert("Allocation failed: " + e.message);
    }
    setLoading(false);
  }

  const subjectMap = Object.fromEntries(subjects.map(s => [s.id, s.name]));
  const profMap = Object.fromEntries(professors.map(p => [p.id, p]));

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <h1 className={styles.title}>Stage 1 — Faculty Allocation</h1>
        <p className={styles.desc}>
          Greedy seniority-based algorithm assigns professors to subjects based on preferences and workload caps.
        </p>
      </div>

      {dataLoaded && (
        <div className={styles.grid2}>
          {/* Professors Panel */}
          <div className={styles.panel}>
            <h2 className={styles.panelTitle}>
              Professors <span className={styles.count}>{professors.length}</span>
            </h2>
            <div className={styles.profList}>
              {professors.map(p => (
                <div key={p.id} className={styles.profCard}>
                  <div className={styles.profHeader}>
                    <span className={styles.profName}>{p.name}</span>
                    <span className={styles.seniorityBadge}>Sen. {p.seniority}</span>
                  </div>
                  <div className={styles.profMeta}>
                    <span className={styles.profId}>{p.id}</span>
                    <span className={styles.prefList}>
                      Prefs: {p.preferences.join(", ")}
                    </span>
                    <span className={styles.load}>Max load: {p.max_load}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Subjects Panel */}
          <div className={styles.panel}>
            <h2 className={styles.panelTitle}>
              Subjects <span className={styles.count}>{subjects.length}</span>
            </h2>
            <div className={styles.subjectList}>
              {subjects.map(s => (
                <div key={s.id} className={styles.subjectCard}>
                  <div className={styles.subjectHeader}>
                    <span className={styles.subjectCode}>{s.id}</span>
                    <span className={styles.sessions}>{s.sessions_per_week}×/week</span>
                  </div>
                  <div className={styles.subjectName}>{s.name}</div>
                  <div className={styles.enrolment}>Enrolment: {s.enrolment}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      <div className={styles.actions}>
        <button
          className={styles.runBtn}
          onClick={runAllocation}
          disabled={loading || !dataLoaded}
        >
          {loading ? "Running allocation…" : "▶ Run Greedy Allocation"}
        </button>
      </div>

      {allocation && (
        <div className={styles.resultSection}>
          <h2 className={styles.resultTitle}>Allocation Result</h2>
          <div className={styles.allocGrid}>
            {allocation.allocation.map(a => (
              <div key={a.subject_id} className={styles.allocCard}>
                <div className={styles.allocSubject}>{a.subject_name}</div>
                <div className={styles.allocArrow}>→</div>
                <div className={styles.allocProf}>{a.prof_name}</div>
                <div className={styles.allocIds}>
                  <span>{a.subject_id}</span>
                  <span>{a.prof_id}</span>
                </div>
              </div>
            ))}
          </div>

          <div className={styles.loadSection}>
            <h3 className={styles.loadTitle}>Professor Workload</h3>
            <div className={styles.loadBars}>
              {Object.entries(allocation.prof_load).map(([pid, load]) => {
                const prof = profMap[pid];
                const pct = Math.round((load / (prof?.max_load || 4)) * 100);
                return (
                  <div key={pid} className={styles.loadRow}>
                    <span className={styles.loadName}>{prof?.name || pid}</span>
                    <div className={styles.loadBar}>
                      <div
                        className={styles.loadFill}
                        style={{ width: `${Math.min(pct, 100)}%`, background: pct > 90 ? "#ef4444" : "#4f9eff" }}
                      />
                    </div>
                    <span className={styles.loadCount}>{load}/{prof?.max_load}</span>
                  </div>
                );
              })}
            </div>
          </div>

          <button className={styles.nextBtn} onClick={() => navigate("/generate")}>
            Proceed to Generate Timetable →
          </button>
        </div>
      )}
    </div>
  );
}
