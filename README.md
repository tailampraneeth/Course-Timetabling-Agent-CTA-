# 🗓️ Course Timetabling Agent (CTA)

An AI-powered course timetable scheduling system that compares five classical and metaheuristic search algorithms to find optimal timetable solutions.

> **4th Semester — Introduction to Artificial Intelligence (IAI) Project**

---

## 📌 Overview

The **Course Timetabling Agent** automatically assigns professors, subjects, rooms, and time slots to sections while satisfying hard constraints (no clashes) and optimising soft constraints (balanced workload, preferred slots).

Five algorithms are implemented and compared side-by-side:

| Algorithm | Category | Strength |
|-----------|----------|----------|
| **BFS** | Uninformed Search | Completeness guarantee (small scale) |
| **DFS** | Uninformed Search | Memory efficient |
| **A\*** | Informed Search | Optimal with admissible heuristic |
| **Hill Climbing** | Local Search | Fast, large-scale |
| **Genetic Algorithm** | Evolutionary | Global optimisation |

---

## 🗂️ Project Structure

```
cta_project/
├── backend/                  # Flask REST API (Python)
│   ├── app.py                # Main API server (port 5000)
│   ├── allocator.py          # Stage 1: Professor-Subject allocation
│   ├── constraints.py        # Hard & soft constraint scoring
│   ├── data.py               # Demo data loader / saver
│   ├── requirements.txt      # Python dependencies
│   ├── algorithms/
│   │   ├── astar.py
│   │   ├── bfs.py
│   │   ├── dfs.py
│   │   ├── genetic.py
│   │   └── hillclimbing.py
│   └── data/                 # JSON data files (auto-generated)
│       ├── professors.json
│       ├── subjects.json
│       ├── sections.json
│       ├── rooms.json
│       ├── slots.json
│       └── results.json
│
└── frontend/                 # React + Vite (port 5173)
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api.js            # Axios base config
        ├── store.js          # Zustand global state
        └── pages/
            ├── HomePage.jsx
            ├── AllocationPage.jsx
            ├── GeneratePage.jsx
            ├── OutputPage.jsx
            └── ComparePage.jsx
```

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.9 + |
| Node.js | 18 + |
| npm | 9 + |

---

## Running the Project

### 1. Backend (Flask API)

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The API will be available at **http://localhost:5000**

Health check: http://localhost:5000/api/health

---

### 2. Frontend (React + Vite)

Open a **second terminal**:

```bash
cd frontend
npm install
npm run dev
```

The app will open at **http://localhost:5173**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health check |
| GET | `/api/data` | Load all demo data |
| GET | `/api/professors` | List professors |
| POST | `/api/professors` | Save custom professors |
| GET | `/api/subjects` | List subjects |
| GET | `/api/sections` | List sections |
| POST | `/api/professors/allocate` | Stage 1: Faculty-Subject allocation |
| POST | `/api/generate` | Stage 2: Generate timetable with chosen algorithm |
| POST | `/api/compare` | Run all 5 algorithms and return comparison stats |
| GET | `/api/results/latest` | Fetch last generated result |

---

## Workflow

```
1. Allocation Stage  ->  Faculty-Subject pairs are assigned (greedy)
2. Generate Stage    ->  Selected algorithm builds the timetable
3. Output / Compare  ->  View results or compare all 5 algorithms
```

---

## Dependencies

### Backend
- flask==3.0.3
- flask-cors==4.0.1

### Frontend
- react ^18, react-router-dom ^6
- axios ^1.7, zustand ^4.5
- recharts ^2.12 (charts for algorithm comparison)
- vite ^5 (build tool)

---

## License

This project is for academic use only.
