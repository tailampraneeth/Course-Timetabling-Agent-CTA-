"""
hillclimbing.py  —  Random-Restart Hill Climbing for Course Timetabling
Starts from a random complete assignment, iteratively swaps slots to reduce
hard-constraint violations. Fast but may get stuck in local optima.
"""

import random, time
from constraints import no_prof_clash, no_room_clash, room_capacity_ok


def _count_violations(timetable, room_capacity, subjects_map):
    """Count total hard-constraint violations in a complete assignment."""
    violations = 0
    # Build flat entry list
    entries = []
    for section, slot_list in timetable.items():
        for e in slot_list:
            entries.append((section, e))

    for i in range(len(entries)):
        sec_i, e_i = entries[i]
        for j in range(i + 1, len(entries)):
            sec_j, e_j = entries[j]
            # Prof clash
            if e_i["prof"] == e_j["prof"] and e_i["slot"] == e_j["slot"]:
                violations += 1
            # Room clash
            if e_i["room"] == e_j["room"] and e_i["slot"] == e_j["slot"] and sec_i != sec_j:
                violations += 1
    return violations


def _random_assignment(tasks, prof_subject_map, subjects_map, slots, rooms, sections):
    """Generate a random (possibly invalid) complete assignment."""
    timetable = {sec["id"]: [] for sec in sections}
    room_ids = [r["id"] for r in rooms]
    used = {sec["id"]: set() for sec in sections}

    for section_id, subj_id in tasks:
        available = [s for s in slots if s not in used[section_id]]
        if not available:
            available = slots  # fallback — accept clash
        slot = random.choice(available)
        room = random.choice(room_ids)
        timetable[section_id].append({
            "subject": subj_id,
            "prof": prof_subject_map.get(subj_id),
            "slot": slot,
            "room": room
        })
        used[section_id].add(slot)
    return timetable


def _swap_move(timetable, slots, rooms):
    """Swap the slot/room of two random entries."""
    import copy
    new_tt = {s: list(v) for s, v in timetable.items()}
    sections = list(new_tt.keys())
    sec = random.choice(sections)
    if len(new_tt[sec]) < 2:
        return new_tt
    i, j = random.sample(range(len(new_tt[sec])), 2)
    new_tt[sec] = list(new_tt[sec])
    e_i = dict(new_tt[sec][i])
    e_j = dict(new_tt[sec][j])
    e_i["slot"], e_j["slot"] = e_j["slot"], e_i["slot"]
    e_i["room"], e_j["room"] = random.choice([r["id"] for r in rooms]), e_i["room"]
    new_tt[sec][i] = e_i
    new_tt[sec][j] = e_j
    return new_tt


def generate(sections, subjects_map, prof_subject_map, professors_map,
             slots, rooms, room_capacity, max_restarts=5, max_iters=2000):
    start = time.time()
    nodes_expanded = 0
    room_ids = [r["id"] for r in rooms]

    tasks = []
    for sec in sections:
        for subj_id in sec["subjects"]:
            subj = subjects_map.get(subj_id, {})
            sessions = subj.get("sessions_per_week", 1)
            for _ in range(sessions):
                tasks.append((sec["id"], subj_id))

    best_tt = None
    best_violations = float("inf")

    for restart in range(max_restarts):
        timetable = _random_assignment(tasks, prof_subject_map, subjects_map,
                                       slots, rooms, sections)
        current_v = _count_violations(timetable, room_capacity, subjects_map)
        nodes_expanded += 1

        for _ in range(max_iters):
            if current_v == 0:
                break
            neighbor = _swap_move(timetable, slots, rooms)
            neighbor_v = _count_violations(neighbor, room_capacity, subjects_map)
            nodes_expanded += 1
            if neighbor_v <= current_v:
                timetable = neighbor
                current_v = neighbor_v

        if current_v < best_violations:
            best_violations = current_v
            best_tt = timetable

        if best_violations == 0:
            break

    return best_tt, {
        "nodes_expanded": nodes_expanded,
        "time": round(time.time() - start, 3),
        "status": "success" if best_violations == 0 else "local_optima",
        "conflicts": best_violations,
        "restarts": max_restarts
    }
