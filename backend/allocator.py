"""
allocator.py  —  Stage 1: Greedy Faculty-Subject Allocation
Algorithm:
  1. Sort professors by seniority (descending)
  2. Each professor claims their preferred subjects (up to max_load)
  3. Unassigned subjects go to professors with remaining capacity
Returns: prof_subject_map  { subject_id: professor_id }
"""

def allocate(professors, subjects):
    """
    professors: list of professor dicts (id, name, seniority, preferences, max_load)
    subjects:   list of subject dicts (id, name, ...)
    Returns:    { subject_id: prof_id }, prof_load { prof_id: count }
    """
    # Sort by seniority descending (senior profs get first pick)
    sorted_profs = sorted(professors, key=lambda p: p["seniority"], reverse=True)
    
    subject_ids = {s["id"] for s in subjects}
    assigned = {}      # subject_id → prof_id
    prof_load = {p["id"]: 0 for p in professors}

    # ── Pass 1: preference-based round-robin assignment ──────────────────────
    made_assignment = True
    while made_assignment and len(assigned) < len(subject_ids):
        made_assignment = False
        
        # Sort by current load (ascending) to balance workload, then seniority (descending)
        candidates = sorted(professors, key=lambda p: (prof_load[p["id"]], -p.get("seniority", 0)))
        
        for prof in candidates:
            if prof_load[prof["id"]] >= prof.get("max_load", 3):
                continue
                
            # Find the first available preferred subject
            for pref in prof.get("preferences", []):
                if pref in subject_ids and pref not in assigned:
                    assigned[pref] = prof["id"]
                    prof_load[prof["id"]] += 1
                    made_assignment = True
                    break  # Only assign 1 subject per round per professor for balance!

    # ── Pass 2: fill remaining subjects ──────────────────────────────────────
    unassigned = [s for s in subject_ids if s not in assigned]
    for subj in unassigned:
        # Pick professor with lowest load who still has capacity
        candidates = [p for p in professors if prof_load[p["id"]] < p.get("max_load", 3)]
        if not candidates:
            # Last resort: expand capacity by allowing load to exceed max_load
            candidates = professors
        
        # Pick the best candidate (lowest load first, breaks ties by seniority)
        best = min(candidates, key=lambda p: (prof_load[p["id"]], -p.get("seniority", 0)))
        assigned[subj] = best["id"]
        prof_load[best["id"]] += 1

    return assigned, prof_load


def get_prof_name(prof_id, professors):
    for p in professors:
        if p["id"] == prof_id:
            return p["name"]
    return prof_id
