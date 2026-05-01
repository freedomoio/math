from model.park import Park
from model.tourist import TOURIST_TYPES
from model.optimizer import run_ga

DAY_TYPES = ["weekday", "weekend", "holiday"]


def solve_all_scenarios():
    park = Park()
    results = {}
    for ttype in TOURIST_TYPES:
        results[ttype] = {}
        for dtype in DAY_TYPES:
            print(f"\n{'='*50}")
            print(f"  Tourist: {ttype} | Day: {dtype}")
            print(f"{'='*50}")
            chrom, fit, details, clock = run_ga(park, ttype, dtype)
            results[ttype][dtype] = {
                "route": chrom,
                "fitness": fit,
                "details": details,
                "total_time": clock,
            }
            print(f"   Total time = {clock:.0f} min  Fitness = {fit:.2f}")
    return results
