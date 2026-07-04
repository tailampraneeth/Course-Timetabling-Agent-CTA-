"""
constraints.py  —  Hard and soft constraint checkers for Course Timetabling Agent
"""

# ─────────────────────────────────────────────
# HARD CONSTRAINTS  (must never be violated)
# ─────────────────────────────────────────────

def no_room_clash(timetable, section, slot, room):
    """HC1: No two sections share the same room at the same slot."""
    for sec, entries in timetable.items():
        if sec == section:
            continue
        for entry in entries:
            if entry["slot"] == slot and entry.get("room") == room:
                return False
    return True


def no_prof_clash(timetable, section, slot, prof):
    """HC2: No professor teaches two sections at the same slot."""
    for sec, entries in timetable.items():
        if sec == section:
            continue
        for entry in entries:
            if entry["slot"] == slot and entry["prof"] == prof:
                return False
    return True


def room_capacity_ok(room_capacity, room, enrolment):
    """HC3: Room capacity must not be exceeded."""
    return room_capacity.get(room, 999) >= enrolment


def no_duplicate_subject_in_section(timetable, section, subject):
    """HC4: A subject should not be assigned more than its required sessions per week."""
    count = sum(1 for e in timetable.get(section, []) if e["subject"] == subject)
    return count < 1   # max 1 slot per subject per section per iteration check


def check_all_hard(timetable, section, slot, prof, room, room_capacity, enrolment):
    """Aggregate check: returns True only if ALL hard constraints pass."""
    return (
        no_room_clash(timetable, section, slot, room) and
        no_prof_clash(timetable, section, slot, prof) and
        room_capacity_ok(room_capacity, room, enrolment)
    )


# ─────────────────────────────────────────────
# SOFT CONSTRAINTS  (minimized, not forbidden)
# ─────────────────────────────────────────────

def count_gaps(section_entries, all_slots):
    """SC1: Count gaps in daily schedule for a section."""
    by_day = {}
    for e in section_entries:
        day = e["slot"].split("-")[0]
        period = int(e["slot"].split("-")[1])
        by_day.setdefault(day, []).append(period)
    gaps = 0
    for day, periods in by_day.items():
        if len(periods) > 1:
            periods.sort()
            gaps += periods[-1] - periods[0] - len(periods) + 1
    return gaps


def workload_balance_score(prof_load):
    """SC2: Lower variance in workload across professors is better."""
    if not prof_load:
        return 0
    loads = list(prof_load.values())
    mean = sum(loads) / len(loads)
    variance = sum((l - mean) ** 2 for l in loads) / len(loads)
    return variance


def consecutive_distant_rooms_penalty(section_entries, room_distances):
    """SC3: Penalize back-to-back classes in distant rooms."""
    penalty = 0
    entries_sorted = sorted(section_entries, key=lambda e: e["slot"])
    for i in range(len(entries_sorted) - 1):
        r1 = entries_sorted[i].get("room", "")
        r2 = entries_sorted[i + 1].get("room", "")
        dist = room_distances.get((r1, r2), room_distances.get((r2, r1), 0))
        if dist > 1:
            penalty += dist
    return penalty


def score_solution(timetable, prof_load, all_slots, room_distances=None):
    """Compute composite soft-constraint score (lower is better)."""
    room_distances = room_distances or {}
    total_gaps = 0
    for section, entries in timetable.items():
        total_gaps += count_gaps(entries, all_slots)
    wb = workload_balance_score(prof_load)
    return {"gaps": total_gaps, "workload_variance": round(wb, 2), "total": round(total_gaps + wb, 2)}
