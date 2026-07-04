"""
app.py  —  Flask REST API for Course Timetabling Agent (CTA)
Run: python app.py  →  http://localhost:5000

Routes:
  GET  /api/data                    → load all demo data
  GET  /api/professors              → list professors
  POST /api/professors              → save custom professors
  GET  /api/subjects                → list subjects
  POST /api/professors/allocate     → Stage 1: faculty-subject allocation
  POST /api/generate                → Stage 2: timetable generation
  GET  /api/compare                 → run all 5 algorithms, return comparison
  GET  /api/results/latest          → last generated result
"""

import os, sys, json, time

# Add backend dir to path so algorithms/ can import constraints
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify
from flask_cors import CORS

import data as demo_data
from allocator import allocate, get_prof_name
from constraints import score_solution

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173", "http://localhost:3000"])

# ── Ensure demo data exists ───────────────────────────────────────────────────
demo_data.save_demo_data()
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
RESULTS_FILE = os.path.join(DATA_DIR, "results.json")


def _load(fname):
    return demo_data.load(fname)


def _save_result(result):
    results = []
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE) as f:
            try:
                results = json.load(f)
            except Exception:
                results = []
    results.insert(0, result)
    results = results[:10]  # keep last 10
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)


def _build_lookup():
    """Build all lookup dicts needed by algorithms."""
    d = demo_data.load_all()
    subjects_map = {s["id"]: s for s in d["subjects"]}
    professors_map = {p["id"]: p for p in d["professors"]}
    room_capacity = {r["id"]: r["capacity"] for r in d["rooms"]}
    return d, subjects_map, professors_map, room_capacity


def _run_algorithm(algo_name, sections, subjects_map, prof_subject_map,
                   professors_map, slots, rooms, room_capacity):
    """Dispatch to the selected algorithm."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "algorithms"))

    kwargs = dict(
        sections=sections,
        subjects_map=subjects_map,
        prof_subject_map=prof_subject_map,
        professors_map=professors_map,
        slots=slots,
        rooms=rooms,
        room_capacity=room_capacity
    )

    if algo_name == "bfs":
        from algorithms import bfs
        return bfs.generate(**kwargs)
    elif algo_name == "dfs":
        from algorithms import dfs
        return dfs.generate(**kwargs)
    elif algo_name == "astar":
        from algorithms import astar
        return astar.generate(**kwargs)
    elif algo_name == "hillclimbing":
        from algorithms import hillclimbing
        return hillclimbing.generate(**kwargs)
    elif algo_name == "genetic":
        from algorithms import genetic
        return genetic.generate(**kwargs)
    else:
        raise ValueError(f"Unknown algorithm: {algo_name}")


# ─────────────────────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/data", methods=["GET"])
def get_all_data():
    d = demo_data.load_all()
    return jsonify(d)


@app.route("/api/professors", methods=["GET"])
def get_professors():
    return jsonify(_load("professors.json"))


@app.route("/api/professors", methods=["POST"])
def save_professors():
    profs = request.get_json()
    with open(os.path.join(DATA_DIR, "professors.json"), "w") as f:
        json.dump(profs, f, indent=2)
    return jsonify({"status": "saved", "count": len(profs)})


@app.route("/api/subjects", methods=["GET"])
def get_subjects():
    return jsonify(_load("subjects.json"))


@app.route("/api/sections", methods=["GET"])
def get_sections():
    return jsonify(_load("sections.json"))


@app.route("/api/professors/allocate", methods=["POST"])
def allocate_professors():
    """Stage 1: Greedy faculty-subject allocation."""
    d, subjects_map, professors_map, room_capacity = _build_lookup()
    body = request.get_json(silent=True) or {}

    professors = body.get("professors", d["professors"])
    subjects = body.get("subjects", d["subjects"])

    prof_subject_map, prof_load = allocate(professors, subjects)

    # Build enriched response
    allocation = []
    for subj_id, prof_id in prof_subject_map.items():
        allocation.append({
            "subject_id": subj_id,
            "subject_name": subjects_map.get(subj_id, {}).get("name", subj_id),
            "prof_id": prof_id,
            "prof_name": get_prof_name(prof_id, professors)
        })

    return jsonify({
        "prof_subject_map": prof_subject_map,
        "prof_load": prof_load,
        "allocation": allocation
    })


@app.route("/api/generate", methods=["POST"])
def generate_timetable():
    """Stage 2: Run selected algorithm and return timetable."""
    body = request.get_json(silent=True) or {}
    algo = body.get("algorithm", "astar")
    section_filter = body.get("sections", None)
    prof_subject_map = body.get("prof_subject_map", None)

    d, subjects_map, professors_map, room_capacity = _build_lookup()

    sections = d["sections"]
    if section_filter:
        sections = [s for s in sections if s["id"] in section_filter]

    if not prof_subject_map:
        prof_subject_map, _ = allocate(d["professors"], d["subjects"])

    timetable, stats = _run_algorithm(
        algo, sections, subjects_map, prof_subject_map,
        professors_map, d["slots"], d["rooms"], room_capacity
    )

    if timetable is None:
        return jsonify({"error": "No solution found", "stats": stats}), 422

    # Compute soft-constraint score
    prof_load_count = {}
    for sec_entries in timetable.values():
        for e in sec_entries:
            prof_load_count[e["prof"]] = prof_load_count.get(e["prof"], 0) + 1

    soft_score = score_solution(timetable, prof_load_count, d["slots"])

    # Enrich timetable with names
    enriched = {}
    for section_id, entries in timetable.items():
        enriched[section_id] = []
        for e in entries:
            enriched[section_id].append({
                **e,
                "subject_name": subjects_map.get(e["subject"], {}).get("name", e["subject"]),
                "prof_name": get_prof_name(e["prof"], d["professors"])
            })

    result = {
        "algorithm": algo,
        "timetable": enriched,
        "stats": stats,
        "soft_score": soft_score,
        "sections_count": len(sections),
        "timestamp": time.strftime("%Y-%m-%d %Human:%M:%S")
    }
    _save_result(result)
    return jsonify(result)


@app.route("/api/compare", methods=["POST"])
def compare_algorithms():
    """Run all 5 algorithms on the same dataset and return comparison."""
    body = request.get_json(silent=True) or {}
    section_filter = body.get("sections", None)

    d, subjects_map, professors_map, room_capacity = _build_lookup()
    sections = d["sections"]
    if section_filter:
        sections = [s for s in sections if s["id"] in section_filter]

    # Customized loads for exact methods to prevent hanging while demonstrating scale limits
    bfs_sections = [{**sections[0], "subjects": sections[0]["subjects"][:1]}] if sections else []
    dfs_sections = sections[:7]     # 7 sections for DFS
    astar_sections = sections[:2]   # 2 sections for A* (heuristic is slow to compute)
    large_sections = sections       # Metaheuristics can handle the full dataset

    prof_subject_map, _ = allocate(d["professors"], d["subjects"])

    comparison = []
    algos = [
        ("bfs", bfs_sections, "Tiny (1 Subject)"),
        ("dfs", dfs_sections, "Medium (7 sections)"),
        ("astar", astar_sections, "Small (2 sections)"),
        ("hillclimbing", large_sections, "Full (all sections)"),
        ("genetic", large_sections, "Full (all sections)"),
    ]

    for algo, secs, scale in algos:
        try:
            _, stats = _run_algorithm(
                algo, secs, subjects_map, prof_subject_map,
                professors_map, d["slots"], d["rooms"], room_capacity
            )
            comparison.append({
                "algorithm": algo,
                "scale": scale,
                "sections": len(secs),
                **stats
            })
        except Exception as ex:
            comparison.append({"algorithm": algo, "error": str(ex)})

    return jsonify({"comparison": comparison})


@app.route("/api/results/latest", methods=["GET"])
def get_latest_result():
    if not os.path.exists(RESULTS_FILE):
        return jsonify({"error": "No results yet"}), 404
    with open(RESULTS_FILE) as f:
        results = json.load(f)
    return jsonify(results[0] if results else {})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "CTA Backend running"})


if __name__ == "__main__":
    print("=" * 60)
    print("  Course Timetabling Agent — Flask Backend")
    print("  http://localhost:5000/api/health")
    print("=" * 60)
    app.run(debug=True, port=5000)
