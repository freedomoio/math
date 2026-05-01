import random
from copy import deepcopy
from model.park import Park
from model.tourist import utility

PENALTY_FACTOR = 50.0


def generate_realtime_queue(park, day_type, variance=0.4):
    rt = {}
    for a in park.normal_attractions():
        base = park.queue_time(a["id"], 180, day_type)
        noise = random.uniform(-variance, variance) * base
        rt[a["id"]] = max(0, int(base + noise))
    return rt


def simulate_with_realtime(route_ids, park, tourist_type, rt_queue, start_minute=30):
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
                details.append((a["name"], clock - walk_time, 0, 0, "错过"))
                prev_id = attr_id
                continue
            q_time = 0
        else:
            if clock > park.park_open():
                break
            q_time = rt_queue.get(attr_id, park.queue_time(attr_id, clock, "weekday"))

        clock += q_time
        if clock > park.park_open():
            break

        dur = a["duration"]
        u = utility(a, tourist_type)
        total_util += u

        details.append((a["name"], clock - q_time - dur, q_time, dur, "完成"))
        clock += dur
        prev_id = attr_id

    penalty = max(0, clock - park.park_open()) * PENALTY_FACTOR
    fitness = total_util - penalty
    return fitness, details, clock


def local_adjust(route, park, tourist_type, rt_queue):
    current_fit, _, _ = simulate_with_realtime(route, park, tourist_type, rt_queue)
    best_route = route[:]
    best_fit = current_fit
    timed_ids = [a["id"] for a in park.timed_shows()]
    normal_ids = [a["id"] for a in park.normal_attractions()]
    improved = False

    for i in range(len(route)):
        if route[i] in timed_ids:
            continue
        for j in range(i + 1, len(route)):
            if route[j] in timed_ids:
                continue
            candidate = best_route[:]
            candidate[i], candidate[j] = candidate[j], candidate[i]
            fit, _, _ = simulate_with_realtime(candidate, park, tourist_type, rt_queue)
            if fit > best_fit:
                best_fit = fit
                best_route = candidate
                improved = True

    if not improved:
        for i in range(len(route)):
            if route[i] in timed_ids:
                continue
            unused = [x for x in normal_ids if x not in best_route]
            if unused:
                orig = best_route[i]
                best_fit_before = best_fit
                for new_id in unused:
                    candidate = best_route[:]
                    candidate[i] = new_id
                    fit, _, _ = simulate_with_realtime(candidate, park, tourist_type, rt_queue)
                    if fit > best_fit:
                        best_fit = fit
                        best_route = candidate
                if best_fit > best_fit_before:
                    break

    return best_route, best_fit


def adjust_all_scenarios(offline_results):
    park = Park()
    adjusted = {}
    for ttype, day_dict in offline_results.items():
        adjusted[ttype] = {}
        for dtype, result in day_dict.items():
            print(f"\n--- Real-time adjust: {ttype} / {dtype} ---")
            rt_queue = generate_realtime_queue(park, dtype)
            new_route, new_fit = local_adjust(
                result["route"], park, ttype, rt_queue
            )
            fit, details, clock = simulate_with_realtime(new_route, park, ttype, rt_queue)
            adjusted[ttype][dtype] = {
                "route": new_route,
                "fitness": fit,
                "details": details,
                "total_time": clock,
                "change": new_fit - result["fitness"],
            }
            print(f"   Real-time queue diffs: " + ", ".join(
                f"{park.get_attraction(k)['name']}: {v}min"
                for k, v in sorted(rt_queue.items(), key=lambda x: -x[1])[:5]
            ))
            print(f"   Route changed: {new_route != result['route']}")
            print(f"   Fitness: {result['fitness']:.2f} -> {fit:.2f}  (delta: {new_fit - result['fitness']:+.2f})")
    return adjusted
