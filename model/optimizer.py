import random
import numpy as np
from copy import deepcopy

POP_SIZE = 200
GENERATIONS = 300
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.15
ELITE_SIZE = 10
PENALTY_FACTOR = 50.0


def simulate_route(route_ids, park, tourist_type, day_type, start_minute=30):
    clock = start_minute
    total_util = 0.0
    details = []
    prev_id = None

    for attr_id in route_ids:
        a = park.get_attraction(attr_id)
        if prev_id is not None:
            walk_time = park.time_matrix[prev_id][attr_id]
        else:
            walk_time = park.time_matrix[0][attr_id]
        clock += walk_time

        if a["timed_show"]:
            show_start = a["show_time"]
            if clock < show_start - 10:
                clock = show_start + int(a["duration"] * 0.5)
            elif clock < show_start + a["duration"]:
                clock = show_start + a["duration"]
            else:
                total_util += 0
                details.append((a["name"], clock - walk_time, 0, 0, "错过"))
                prev_id = attr_id
                continue
            q_time = 0
        else:
            if clock > park.park_open():
                break
            q_time = park.queue_time(attr_id, clock, day_type)

        clock += q_time
        if clock > park.park_open():
            break

        from model.tourist import utility
        dur = a["duration"]
        u = utility(a, tourist_type)
        total_util += u

        details.append((a["name"], clock - q_time - dur, q_time, dur, "完成"))
        clock += dur
        prev_id = attr_id

    penalty = max(0, clock - park.park_open()) * PENALTY_FACTOR
    fitness = total_util - penalty
    return fitness, details, clock


def build_initial_population(park, pop_size=POP_SIZE):
    timed = [a["id"] for a in park.timed_shows()]
    normal = [a["id"] for a in park.normal_attractions()]
    pop = []
    for _ in range(pop_size):
        perm = normal[:]
        random.shuffle(perm)
        chrom = perm[:] + timed[:]
        pop.append(chrom)
    return pop


def tournament_select(population, fitnesses, k=3):
    idx = random.sample(range(len(population)), k)
    best = max(idx, key=lambda i: fitnesses[i])
    return population[best][:]


def order_crossover(parent1, parent2):
    size = len(parent1)
    child = [None] * size
    a, b = sorted(random.sample(range(size), 2))
    child[a:b] = parent1[a:b]
    p2_idx = 0
    for i in range(size):
        if child[i] is None:
            while parent2[p2_idx] in child:
                p2_idx += 1
            child[i] = parent2[p2_idx]
            p2_idx += 1
    return child


def swap_mutation(chrom):
    size = len(chrom)
    i, j = random.sample(range(size), 2)
    chrom[i], chrom[j] = chrom[j], chrom[i]
    return chrom


def eval_fitness(chrom, park, tourist_type, day_type):
    return simulate_route(chrom, park, tourist_type, day_type)[0]


def run_ga(park, tourist_type, day_type, pop_size=POP_SIZE, gens=GENERATIONS,
           crossover_rate=CROSSOVER_RATE, mutation_rate=MUTATION_RATE,
           elite_size=ELITE_SIZE):
    population = build_initial_population(park, pop_size)
    timed_ids = [a["id"] for a in park.timed_shows()]

    best_chrom = None
    best_fitness = -1e9

    for gen in range(gens):
        fitnesses = [eval_fitness(ch, park, tourist_type, day_type) for ch in population]

        sorted_indices = np.argsort(fitnesses)[::-1]
        ranked = [population[i] for i in sorted_indices]
        ranked_fit = [fitnesses[i] for i in sorted_indices]

        if ranked_fit[0] > best_fitness:
            best_fitness = ranked_fit[0]
            best_chrom = ranked[0][:]

        new_pop = []
        for i in range(elite_size):
            new_pop.append(ranked[i][:])

        while len(new_pop) < pop_size:
            p1 = tournament_select(population, fitnesses)
            p2 = tournament_select(population, fitnesses)
            if random.random() < crossover_rate:
                child = order_crossover(p1, p2)
            else:
                child = p1[:]
            if random.random() < mutation_rate:
                non_timed = [g for g in child if g not in timed_ids]
                if len(non_timed) >= 2:
                    a, b = random.sample(range(len(child)), 2)
                    if child[a] not in timed_ids and child[b] not in timed_ids:
                        child[a], child[b] = child[b], child[a]
            new_pop.append(child)

        population = new_pop

        if gen % 50 == 0:
            print(f"   Gen {gen:3d}  Best fitness = {best_fitness:.2f}")

    fit, details, clock = simulate_route(best_chrom, park, tourist_type, day_type)
    return best_chrom, fit, details, clock
