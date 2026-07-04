import React, { useState } from "react";
import api from "../api";
import { useStore } from "../store";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  LineChart, Line, ResponsiveContainer
} from "recharts";
import styles from "./ComparePage.module.css";

const ALGO_COLORS = {
  bfs: "#7c5cfc",
  dfs: "#6b7a9a",
  astar: "#22c55e",
  hillclimbing: "#f59e0b",
  genetic: "#ef4444"
};

export default function ComparePage() {
  const { comparison, setComparison } = useStore();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function runComparison() {
    setLoading(true);
    setError(null);
    try {
      const res = await api.post("/compare");
      setComparison(res.data.comparison);
    } catch (e) {
      setError(e.response?.data?.error || e.message);
    }
    setLoading(false);
  }

  const timeData = comparison?.map(c => ({
    name: c.algorithm === "hillclimbing" ? "HC" : c.algorithm.toUpperCase(),
    time: c.time ?? 0,
    conflicts: c.conflicts ?? 0,
    nodes: (c.nodes_expanded || 0)
  }));

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <h1 className={styles.title}>Algorithm Comparison</h1>
        <p className={styles.desc}>
          Run all 5 algorithms on the same dataset and compare their performance across key metrics.
        </p>
      </div>

      <button className={styles.runBtn} onClick={runComparison} disabled={loading}>
        {loading ? "Running all 5 algorithms…" : "▶ Run Full Comparison"}
      </button>

      {error && <div className={styles.error}>{error}</div>}

      {comparison && (
        <>
          {/* Summary Table */}
          <div className={styles.tableSection}>
            <h2 className={styles.sectionTitle}>Table I — Algorithm Comparison</h2>
            <div className={styles.tableWrapper}>
              <table className={styles.table}>
                <thead>
                  <tr>
                    <th>Algorithm</th>
                    <th>Scale</th>
                    <th>Sections</th>
                    <th>Complete</th>
                    <th>Optimal</th>
                    <th>Time (s)</th>
                    <th>Nodes</th>
                    <th>Conflicts</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.map(c => (
                    <tr key={c.algorithm}>
                      <td>
                        <span className={styles.algoName} style={{ color: ALGO_COLORS[c.algorithm] }}>
                          {c.algorithm === "hillclimbing" ? "Hill Climbing" : c.algorithm.toUpperCase()}
                        </span>
                      </td>
                      <td className={styles.muted}>{c.scale || "—"}</td>
                      <td className={styles.mono}>{c.sections || "—"}</td>
                      <td>{["bfs", "astar"].includes(c.algorithm) ? "✓" : "✗"}</td>
                      <td>{["bfs", "astar"].includes(c.algorithm) ? "✓" : c.algorithm === "genetic" ? "≈" : "✗"}</td>
                      <td className={styles.mono}>{c.time ?? "—"}</td>
                      <td className={styles.mono}>{c.nodes_expanded?.toLocaleString() ?? "—"}</td>
                      <td className={`${styles.mono} ${c.conflicts === 0 ? styles.green : styles.warn}`}>
                        {c.conflicts ?? "—"}
                      </td>
                      <td>
                        <span className={`${styles.statusChip} ${c.status === "success" ? styles.success :
                          c.status === "near_optimal" ? styles.near :
                            c.status === "local_optima" ? styles.local :
                              styles.fail
                          }`}>
                          {c.status || c.error || "—"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Charts */}
          <div className={styles.charts}>
            <div className={styles.chart}>
              <h3 className={styles.chartTitle}>Execution Time (seconds)</h3>
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={timeData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#252d3d" />
                  <XAxis dataKey="name" tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <Tooltip
                    contentStyle={{ background: "#141820", border: "1px solid #252d3d", borderRadius: 8 }}
                    labelStyle={{ color: "#e8eaf0" }}
                  />
                  <Bar dataKey="time" fill="#4f9eff" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className={styles.chart}>
              <h3 className={styles.chartTitle}>Conflicts Remaining</h3>
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={timeData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#252d3d" />
                  <XAxis dataKey="name" tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <Tooltip
                    contentStyle={{ background: "#141820", border: "1px solid #252d3d", borderRadius: 8 }}
                  />
                  <Bar dataKey="conflicts" fill="#ef4444" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className={styles.chart}>
              <h3 className={styles.chartTitle}>Nodes Expanded</h3>
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={timeData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#252d3d" />
                  <XAxis dataKey="name" tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#6b7a9a", fontSize: 12 }} />
                  <Tooltip
                    contentStyle={{ background: "#141820", border: "1px solid #252d3d", borderRadius: 8 }}
                  />
                  <Bar dataKey="nodes" fill="#7c5cfc" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Key findings */}
          <div className={styles.findings}>
            <h2 className={styles.sectionTitle}>Key Findings</h2>
            <div className={styles.findingGrid}>
              {[
                { algo: "A*", color: "#22c55e", finding: "Optimal and conflict-free. Best for reliable solutions, though slower." },
                { algo: "GA", color: "#ef4444", finding: "Scalable approach, but requires tuning. May produce suboptimal solutions." },
                { algo: "HC", color: "#f59e0b", finding: "Very fast but may result in conflicts due to local optima." },
                { algo: "BFS", color: "#7c5cfc", finding: "Complete but impractical due to exponential growth." },
                { algo: "DFS", color: "#6b7a9a", finding: "Memory-efficient and performs well on small to medium instances." },
              ].map(f => (
                <div key={f.algo} className={styles.findingCard} style={{ borderLeftColor: f.color }}>
                  <span className={styles.findingAlgo} style={{ color: f.color }}>{f.algo}</span>
                  <p className={styles.findingText}>{f.finding}</p>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
