"""
genetic.py  —  Genetic Algorithm for Course Timetabling (LARGE INSTANCES)
Chromosome: ordered list of (section, subject, slot, room) gene tuples
Population: 50 chromosomes
Selection: Tournament (size=3), Crossover: single-point (0.85), Mutation (0.05)
Elitism: top 2 carried forward each generation
Runs 200 generations or until zero-violation chromosome found.
"""

import random, time, copy


def _count_violations(chromosome, room_capacity, subjects_map):
    """Fitness: lower violations = higher fitness."""
    violations = 0
    for i in range(len(chromosome)):
        for j in range(i + 1, len(chromosome)):
            g_i = chromosome[i]
            g_j = chromosome[j]
            # Prof clash: same prof, same slot, different section
            if (g_i["prof"] == g_j["prof"] and
                    g_i["slot"] == g_j["slot"] and
                    g_i["section"] != g_j["section"]):
                violations += 1
            # Room clash: same room, same slot
            if (g_i["room"] == g_j["room"] and
                    g_i["slot"] == g_j["slot"] and
                    g_i["section"] != g_j["section"]):
                violations += 1
            # Section slot clash: same section, same slot, different subjects
            if (g_i["section"] == g_j["section"] and
                    g_i["slot"] == g_j["slot"] and
                    g_i["subject"] != g_j["subject"]):
                violations += 1
    return violations


def _make_chromosome(tasks, prof_subject_map, slots, room_ids, sections_map):
    """Random chromosome (complete assignment)."""
    used = {t[0]: set() for t in tasks}
    chromosome = []
    for section_id, subj_id in tasks:
        available = [s for s in slots if s not in used[section_id]]
        if not available:
            available = slots
        slot = random.choice(available)
        room = random.choice(room_ids)
        chromosome.append({
            "section": section_id,
            "subject": subj_id,
            "prof": prof_subject_map.get(subj_id, "UNASSIGNED"),
            "slot": slot,
            "room": room
        })
        used[section_id].add(slot)
    return chromosome


def _tournament_select(population, fitnesses, k=3):
    contestants = random.sample(range(len(population)), k)
    best = min(contestants, key=lambda i: fitnesses[i])
    return population[best]


def _crossover(p1, p2):
    if len(p1) < 2:
        return p1, p2
    point = random.randint(1, len(p1) - 1)
    return p1[:point] + p2[point:], p2[:point] + p1[point:]


def _mutate(chromosome, slots, room_ids, rate=0.05):
    chromosome = list(chromosome)
    for i in range(len(chromosome)):
        if random.random() < rate:
            gene = dict(chromosome[i])
            gene["slot"] = random.choice(slots)
            gene["room"] = random.choice(room_ids)
            chromosome[i] = gene
    return chromosome


def generate(sections, subjects_map, prof_subject_map, professors_map,
             slots, rooms, room_capacity,
             pop_size=50, generations=200, crossover_rate=0.85, mutation_rate=0.05):
    start = time.time()
    nodes_expanded = 0
    room_ids = [r["id"] for r in rooms]
    sections_map = {s["id"]: s for s in sections}

    tasks = []
    for sec in sections:
        for subj_id in sec["subjects"]:
            subj = subjects_map.get(subj_id, {})
            sessions = subj.get("sessions_per_week", 1)
            for _ in range(sessions):
                tasks.append((sec["id"], subj_id))

    # Initialize population
    population = [
        _make_chromosome(tasks, prof_subject_map, slots, room_ids, sections_map)
        for _ in range(pop_size)
    ]

    best_chromosome = None
    best_violations = float("inf")
    fitness_history = []

    for gen in range(generations):
        fitnesses = [
            _count_violations(c, room_capacity, subjects_map) for c in population
        ]
        nodes_expanded += pop_size

        gen_best = min(fitnesses)
        fitness_history.append(gen_best)

        if gen_best < best_violations:
            best_violations = gen_best
            best_chromosome = population[fitnesses.index(gen_best)]

        if best_violations == 0:
            break

        # Elitism: keep top 2
        sorted_pop = [x for _, x in sorted(zip(fitnesses, population), key=lambda t: t[0])]
        new_population = sorted_pop[:2]

        # Breed rest
        while len(new_population) < pop_size:
            p1 = _tournament_select(population, fitnesses)
            p2 = _tournament_select(population, fitnesses)
            if random.random() < crossover_rate:
                c1, c2 = _crossover(p1, p2)
            else:
                c1, c2 = list(p1), list(p2)
            c1 = _mutate(c1, slots, room_ids, mutation_rate)
            c2 = _mutate(c2, slots, room_ids, mutation_rate)
            new_population.extend([c1, c2])

        population = new_population[:pop_size]

    # Convert chromosome back to section-keyed timetable
    timetable = {sec["id"]: [] for sec in sections}
    if best_chromosome:
        for gene in best_chromosome:
            timetable[gene["section"]].append({
                "subject": gene["subject"],
                "prof": gene["prof"],
                "slot": gene["slot"],
                "room": gene["room"]
            })

    return timetable, {
        "nodes_expanded": nodes_expanded,
        "time": round(time.time() - start, 3),
        "status": "success" if best_violations == 0 else "near_optimal",
        "conflicts": best_violations,
        "generations": len(fitness_history),
        "fitness_history": fitness_history[-20:]  # last 20 for charts
    }
