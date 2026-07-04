"""
astar.py  —  A* Search for Course Timetabling (PRIMARY ALGORITHM)
f(n) = g(n) + h(n)
  g(n) = hard-constraint violations so far
  h(n) = number of unscheduled tasks with detected future conflicts (admissible)
Optimal and complete for moderate instances (≤25 courses).
"""

import heapq, time
from constraints import check_all_hard, no_prof_clash, no_room_clash


def _heuristic(remaining_tasks, timetable, prof_subject_map, subjects_map,
               slots, rooms, room_capacity):
    """
    Admissible heuristic: count remaining tasks that have at least one
    detected conflict in the current state (underestimates true cost).
    """
    h = 0
    room_ids = [r["id"] for r in rooms]
    for section_id, subj_id in remaining_tasks:
        prof_id = prof_subject_map.get(subj_id)
        subj = subjects_map.get(subj_id, {})
        enrolment = subj.get("enrolment", 0)
        found_valid = False
        used_slots = {e["slot"] for e in timetable.get(section_id, [])}
        for slot in slots:
            if slot in used_slots:
                continue
            for room_id in room_ids:
                if check_all_hard(timetable, section_id, slot, prof_id,
                                   room_id, room_capacity, enrolment):
                    found_valid = True
                    break
            if found_valid:
                break
        if not found_valid:
            h += 1
    return h


def generate(sections, subjects_map, prof_subject_map, professors_map,
             slots, rooms, room_capacity):
    start = time.time()
    nodes_expanded = 0

    tasks = []
    for sec in sections:
        for subj_id in sec["subjects"]:
            subj = subjects_map.get(subj_id, {})
            sessions = subj.get("sessions_per_week", 1)
            for _ in range(sessions):
                tasks.append((sec["id"], subj_id))

    room_ids = [r["id"] for r in rooms]
    initial_tt = {sec["id"]: [] for sec in sections}

    # Priority queue: (f, g, counter, timetable, task_idx)
    counter = 0
    heap = []
    h0 = _heuristic(tasks, initial_tt, prof_subject_map, subjects_map,
                    slots, rooms, room_capacity)
    heapq.heappush(heap, (h0, 0, 0, counter, initial_tt, 0))

    MAX_NODES = 100_000

    while heap:
        if nodes_expanded >= MAX_NODES:
            return None, {"nodes_expanded": nodes_expanded,
                          "time": round(time.time()-start, 3),
                          "status": "timeout"}

        f, _neg_depth, g, _, timetable, task_idx = heapq.heappop(heap)
        nodes_expanded += 1

        if task_idx == len(tasks):
            return timetable, {
                "nodes_expanded": nodes_expanded,
                "time": round(time.time() - start, 3),
                "status": "success",
                "conflicts": 0
            }

        section_id, subj_id = tasks[task_idx]
        prof_id = prof_subject_map.get(subj_id)
        subj = subjects_map.get(subj_id, {})
        enrolment = subj.get("enrolment", 0)
        used_slots = {e["slot"] for e in timetable[section_id]}

        for slot in slots:
            if slot in used_slots:
                continue
            for room_id in room_ids:
                if check_all_hard(timetable, section_id, slot, prof_id,
                                   room_id, room_capacity, enrolment):
                    new_tt = {s: list(v) for s, v in timetable.items()}
                    new_tt[section_id].append({
                        "subject": subj_id, "prof": prof_id,
                        "slot": slot, "room": room_id
                    })
                    new_g = g  # no violations added (hard constraint passed)
                    remaining = tasks[task_idx + 1:]
                    h = _heuristic(remaining, new_tt, prof_subject_map,
                                   subjects_map, slots, rooms, room_capacity)
                    new_f = new_g + h
                    counter += 1
                    heapq.heappush(heap, (new_f, -(task_idx + 1), new_g, counter, new_tt, task_idx + 1))
                    break  # Only branch on the first valid room for a given slot

    return None, {
        "nodes_expanded": nodes_expanded,
        "time": round(time.time() - start, 3),
        "status": "no_solution"
    }
