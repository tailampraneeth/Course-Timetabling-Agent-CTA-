"""
dfs.py  —  Depth-First Search for Course Timetabling
Memory-efficient (O(b·m)) but not complete or optimal.
May fail to find a solution on some runs — baseline algorithm only.
"""

import sys, time
from constraints import check_all_hard

sys.setrecursionlimit(10_000)


def generate(sections, subjects_map, prof_subject_map, professors_map,
             slots, rooms, room_capacity):
    start = time.time()
    nodes_expanded = [0]

    tasks = []
    for sec in sections:
        for subj_id in sec["subjects"]:
            subj = subjects_map.get(subj_id, {})
            sessions = subj.get("sessions_per_week", 1)
            for _ in range(sessions):
                tasks.append((sec["id"], subj_id))

    room_ids = [r["id"] for r in rooms]
    timetable = {sec["id"]: [] for sec in sections}

    def dfs(task_idx):
        if nodes_expanded[0] > 30_000:
            return False  # memory/time guard
        if task_idx == len(tasks):
            return True

        nodes_expanded[0] += 1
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
                    timetable[section_id].append({
                        "subject": subj_id, "prof": prof_id,
                        "slot": slot, "room": room_id
                    })
                    if dfs(task_idx + 1):
                        return True
                    timetable[section_id].pop()
        return False

    success = dfs(0)
    status = "success" if success else "no_solution"
    return (timetable if success else None), {
        "nodes_expanded": nodes_expanded[0],
        "time": round(time.time() - start, 3),
        "status": status,
        "conflicts": 0 if success else -1
    }
