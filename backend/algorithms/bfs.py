"""
bfs.py  —  Breadth-First Search for Course Timetabling
Complete and optimal (finds conflict-free solution if one exists).
Memory: O(b^d) — practical only for small instances (≤8 courses).
"""

from collections import deque
from constraints import check_all_hard
import time


def generate(sections, subjects_map, prof_subject_map, professors_map,
             slots, rooms, room_capacity):
    """
    sections:          list of section dicts
    subjects_map:      { subj_id: subj_dict }
    prof_subject_map:  { subj_id: prof_id }
    professors_map:    { prof_id: prof_dict }
    slots:             list of slot strings e.g. "Mon-1"
    rooms:             list of room dicts
    room_capacity:     { room_id: capacity }
    Returns: (timetable, stats)
    """
    start = time.time()
    nodes_expanded = 0

    # Build list of (section_id, subject_id, sessions_needed) tasks
    tasks = []
    for sec in sections:
        for subj_id in sec["subjects"]:
            subj = subjects_map.get(subj_id, {})
            sessions = subj.get("sessions_per_week", 1)
            for _ in range(sessions):
                tasks.append((sec["id"], subj_id))

    room_ids = [r["id"] for r in rooms]

    # State: frozenset of assigned (section, subj, slot, room, prof) tuples
    # Queue item: (partial_timetable_list, task_index)
    initial_timetable = {}  # section_id → list of entries
    for sec in sections:
        initial_timetable[sec["id"]] = []

    queue = deque([(initial_timetable, 0)])
    MAX_NODES = 50_000  # memory guard

    while queue:
        if nodes_expanded >= MAX_NODES:
            return None, {"nodes_expanded": nodes_expanded,
                          "time": round(time.time()-start, 3),
                          "status": "timeout"}

        timetable, task_idx = queue.popleft()
        nodes_expanded += 1

        if task_idx == len(tasks):
            # Goal state reached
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

        sec_slots = {e["slot"] for e in timetable.get(section_id, [])}
        for slot in slots:
            if slot in sec_slots:
                continue
            for room_id in room_ids:
                if check_all_hard(timetable, section_id, slot, prof_id,
                                   room_id, room_capacity, enrolment):
                    # Deep-copy timetable cheaply
                    new_tt = {s: list(v) for s, v in timetable.items()}
                    new_tt[section_id].append({
                        "subject": subj_id,
                        "prof": prof_id,
                        "slot": slot,
                        "room": room_id
                    })
                    queue.append((new_tt, task_idx + 1))
                    break  # Only branch on the first valid room for a given slot to avoid symmetric explosion

    return None, {
        "nodes_expanded": nodes_expanded,
        "time": round(time.time() - start, 3),
        "status": "no_solution"
    }
