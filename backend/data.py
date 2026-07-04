"""
data.py  —  Demo dataset + data loader for Course Timetabling Agent
Generates realistic data for 4 branches, 14 sections, 12 professors
"""

import json, os

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ── DEMO PROFESSORS (12) ──────────────────────────────────────────────────────
DEMO_PROFESSORS = [
    {"id": "P01", "name": "Dr. Arun Sharma",    "seniority": 10, "preferences": ["DBMS", "OS"], "max_load": 3},
    {"id": "P02", "name": "Dr. Meera Nair",     "seniority": 9,  "preferences": ["AI", "ML"],   "max_load": 3},
    {"id": "P03", "name": "Dr. Suresh Kumar",   "seniority": 8,  "preferences": ["CN", "OS"],   "max_load": 3},
    {"id": "P04", "name": "Dr. Priya Iyer",     "seniority": 7,  "preferences": ["DS", "ALGO"], "max_load": 3},
    {"id": "P05", "name": "Prof. Ravi Menon",   "seniority": 6,  "preferences": ["MATH", "DBMS"],"max_load": 4},
    {"id": "P06", "name": "Prof. Lakshmi S",    "seniority": 5,  "preferences": ["AI", "DS"],   "max_load": 4},
    {"id": "P07", "name": "Dr. Vijay Rao",      "seniority": 9,  "preferences": ["ML", "ALGO"], "max_load": 3},
    {"id": "P08", "name": "Prof. Anitha G",     "seniority": 4,  "preferences": ["CN", "MATH"], "max_load": 4},
    {"id": "P09", "name": "Dr. Rajesh T",       "seniority": 8,  "preferences": ["DBMS", "CN"], "max_load": 3},
    {"id": "P10", "name": "Prof. Sindhu M",     "seniority": 3,  "preferences": ["DS", "OS"],   "max_load": 4},
    {"id": "P11", "name": "Dr. Kiran Pai",      "seniority": 7,  "preferences": ["ML", "AI"],   "max_load": 3},
    {"id": "P12", "name": "Prof. Deepa R",      "seniority": 2,  "preferences": ["MATH", "ALGO"],"max_load": 4},
]

# ── DEMO SUBJECTS (per section) ───────────────────────────────────────────────
DEMO_SUBJECTS = [
    {"id": "AI",   "name": "Artificial Intelligence",  "sessions_per_week": 3, "enrolment": 60},
    {"id": "ML",   "name": "Machine Learning",         "sessions_per_week": 3, "enrolment": 55},
    {"id": "DS",   "name": "Data Structures",          "sessions_per_week": 4, "enrolment": 65},
    {"id": "ALGO", "name": "Algorithms",               "sessions_per_week": 3, "enrolment": 60},
    {"id": "DBMS", "name": "Database Management",      "sessions_per_week": 3, "enrolment": 58},
    {"id": "OS",   "name": "Operating Systems",        "sessions_per_week": 3, "enrolment": 62},
    {"id": "CN",   "name": "Computer Networks",        "sessions_per_week": 3, "enrolment": 57},
    {"id": "MATH", "name": "Discrete Mathematics",     "sessions_per_week": 3, "enrolment": 70},
]

# ── SECTIONS (14 across 4 branches) ──────────────────────────────────────────
DEMO_SECTIONS = [
    {"id": "AIML-A", "branch": "AIML", "subjects": ["AI", "ML", "DS", "ALGO", "MATH"]},
    {"id": "AIML-B", "branch": "AIML", "subjects": ["AI", "ML", "DS", "ALGO", "MATH"]},
    {"id": "AIML-C", "branch": "AIML", "subjects": ["AI", "ML", "DS", "ALGO", "MATH"]},
    {"id": "CS-A",   "branch": "CS",   "subjects": ["DS", "ALGO", "OS", "CN", "DBMS"]},
    {"id": "CS-B",   "branch": "CS",   "subjects": ["DS", "ALGO", "OS", "CN", "DBMS"]},
    {"id": "CS-C",   "branch": "CS",   "subjects": ["DS", "ALGO", "OS", "CN", "DBMS"]},
    {"id": "CS-D",   "branch": "CS",   "subjects": ["DS", "ALGO", "OS", "CN", "DBMS"]},
    {"id": "IT-A",   "branch": "IT",   "subjects": ["CN", "OS", "DBMS", "DS", "MATH"]},
    {"id": "IT-B",   "branch": "IT",   "subjects": ["CN", "OS", "DBMS", "DS", "MATH"]},
    {"id": "IT-C",   "branch": "IT",   "subjects": ["CN", "OS", "DBMS", "DS", "MATH"]},
    {"id": "DSE-A",  "branch": "DSE",  "subjects": ["AI", "ML", "DBMS", "ALGO", "MATH"]},
    {"id": "DSE-B",  "branch": "DSE",  "subjects": ["AI", "ML", "DBMS", "ALGO", "MATH"]},
    {"id": "DSE-C",  "branch": "DSE",  "subjects": ["AI", "ML", "DBMS", "ALGO", "MATH"]},
    {"id": "DSE-D",  "branch": "DSE",  "subjects": ["AI", "ML", "DBMS", "ALGO", "MATH"]},
]

# ── ROOMS ─────────────────────────────────────────────────────────────────────
DEMO_ROOMS = [
    {"id": "R101", "capacity": 70}, {"id": "R102", "capacity": 65},
    {"id": "R103", "capacity": 60}, {"id": "R104", "capacity": 75},
    {"id": "R105", "capacity": 65}, {"id": "R201", "capacity": 70},
    {"id": "R202", "capacity": 60}, {"id": "R203", "capacity": 65},
    {"id": "R204", "capacity": 70}, {"id": "R205", "capacity": 60},
    {"id": "R301", "capacity": 80}, {"id": "R302", "capacity": 75},
]

# ── SLOTS (Mon-Fri × 6 periods) ───────────────────────────────────────────────
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
PERIODS = [1, 2, 3, 4, 5, 6]
DEMO_SLOTS = [f"{d}-{p}" for d in DAYS for p in PERIODS]  # 30 slots


def save_demo_data():
    """Write demo JSON files to data/ directory."""
    files = {
        "professors.json": DEMO_PROFESSORS,
        "subjects.json": DEMO_SUBJECTS,
        "sections.json": DEMO_SECTIONS,
        "rooms.json": DEMO_ROOMS,
        "slots.json": DEMO_SLOTS,
    }
    for fname, obj in files.items():
        path = os.path.join(DATA_DIR, fname)
        if not os.path.exists(path):
            with open(path, "w") as f:
                json.dump(obj, f, indent=2)
    print("[data] Demo data files created in", DATA_DIR)


def load(fname):
    path = os.path.join(DATA_DIR, fname)
    with open(path) as f:
        return json.load(f)


def load_all():
    return {
        "professors": load("professors.json"),
        "subjects": load("subjects.json"),
        "sections": load("sections.json"),
        "rooms": load("rooms.json"),
        "slots": load("slots.json"),
    }


if __name__ == "__main__":
    save_demo_data()
    print("Saved. Slots:", len(DEMO_SLOTS))
