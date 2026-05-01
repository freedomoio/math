import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from solver.problem1 import solve_all_scenarios
from solver.problem2 import adjust_all_scenarios
from utils.visualize import plot_map, plot_timeline, plot_comparison, print_route
from model.park import Park


def main():
    print("=" * 70)
    print("  Shanghai Disneyland Tour Route Optimization System")
    print("=" * 70)

    park = Park()

    print("\n>>> [Problem 1] Solving offline route planning for 9 scenarios...")
    results = solve_all_scenarios()

    print("\n\n>>> Route Details:")
    print_route(results)

    print("\n\n>>> [Problem 2] Simulating real-time queue adjustments...")
    adjusted = adjust_all_scenarios(results)

    print("\n\n>>> Generating visualizations...")
    map_path = plot_map(park, results, title="Tour Route Map - Problem 1")
    print(f"  Route map saved to: {map_path}")

    for ttype in results:
        for dtype in results[ttype]:
            timeline_path = plot_timeline(
                results[ttype][dtype]["details"], ttype, dtype
            )
            print(f"  Timeline saved to: {timeline_path}")

    comp_path = plot_comparison(results)
    print(f"  Comparison chart saved to: {comp_path}")

    print("\n" + "=" * 70)
    print("  All tasks completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
