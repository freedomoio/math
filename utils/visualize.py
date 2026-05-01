import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

ZONE_COLORS = {
    "探险岛": "#8B4513",
    "明日世界": "#00CED1",
    "梦幻世界": "#FF69B4",
    "宝藏湾": "#DAA520",
    "玩具总动员": "#32CD32",
    "奇想花园": "#9370DB",
    "米奇大街": "#FF6347",
}

TOURIST_COLORS = {
    "普通游客": "#1f77b4",
    "家庭亲子游": "#2ca02c",
    "情侣游": "#d62728",
}


def plot_map(park, results, title="Tour Route Planning", filename="map.png"):
    fig, ax = plt.subplots(figsize=(14, 10))

    for a in park.attractions:
        zone = a["zone"]
        color = ZONE_COLORS.get(zone, "#999")
        ax.scatter(a["x"], a["y"], c=color, s=200, edgecolors="black",
                   linewidths=1.5, zorder=5)
        ax.annotate(a["name"], (a["x"] + 0.8, a["y"] + 0.8),
                    fontsize=7, ha="left", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                              alpha=0.8, edgecolor="gray"))

    legend_patches = [mpatches.Patch(color=c, label=z) for z, c in ZONE_COLORS.items()]
    ax.legend(handles=legend_patches, loc="upper right", fontsize=8, title="Zones")

    for ttype in results:
        for dtype in results[ttype]:
            route = results[ttype][dtype]["route"]
            color = TOURIST_COLORS[ttype]
            x_vals = [park.get_attraction(i)["x"] for i in route]
            y_vals = [park.get_attraction(i)["y"] for i in route]
            ax.plot(x_vals, y_vals, "-o", color=color, linewidth=1.2,
                    markersize=5, alpha=0.6)

    route_patches = [mpatches.Patch(color=c, label=t) for t, c in TOURIST_COLORS.items()]
    ax.add_artist(ax.legend(handles=route_patches, loc="upper left", fontsize=8, title="Tourist Type"))

    ax.set_xlabel("X coordinate", fontsize=12)
    ax.set_ylabel("Y coordinate", fontsize=12)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 65)
    plt.tight_layout()
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_timeline(details, tourist_type, day_type, filename=None):
    if filename is None:
        filename = f"timeline_{tourist_type}_{day_type}.png"
    fig, ax = plt.subplots(figsize=(16, 6))

    clock = 30
    y = 0
    labels = []
    for name, start_time, q_time, duration, status in details:
        if status == "错过":
            continue
        actual_start = clock + q_time
        ax.barh(y, q_time, left=clock, height=0.6, color="#ffcccc", edgecolor="#cc0000", label="排队" if y == 0 else "")
        ax.barh(y, duration, left=actual_start, height=0.6, color=TOURIST_COLORS.get(tourist_type, "#1f77b4"), edgecolor="black", label="游玩" if y == 0 else "")
        labels.append(name)
        clock += q_time + duration
        y += 1

    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("时间 (分钟)", fontsize=12)
    ax.set_title(f"Timeline - {tourist_type} ({day_type})", fontsize=14, fontweight="bold")
    handles, lbls = ax.get_legend_handles_labels()
    by_label = dict(zip(lbls, handles))
    ax.legend(by_label.values(), by_label.keys(), loc="upper right")
    ax.grid(True, alpha=0.3, axis="x")
    plt.tight_layout()
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_comparison(results, filename="comparison.png"):
    fig, ax = plt.subplots(figsize=(12, 6))
    day_types = ["weekday", "weekend", "holiday"]
    x = np.arange(len(day_types))
    width = 0.25

    for idx, ttype in enumerate(results):
        fitnesses = [results[ttype][d]["fitness"] for d in day_types]
        bars = ax.bar(x + idx * width, fitnesses, width, label=ttype, color=TOURIST_COLORS[ttype])
        for bar, val in zip(bars, fitnesses):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                    f"{val:.0f}", ha="center", fontsize=8)

    ax.set_xlabel("Day Type", fontsize=12)
    ax.set_ylabel("Fitness Score", fontsize=12)
    ax.set_title("Tour Route Fitness Comparison", fontsize=14, fontweight="bold")
    ax.set_xticks(x + width)
    ax.set_xticklabels(day_types)
    ax.legend(fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def print_route(results):
    for ttype in results:
        for dtype in results[ttype]:
            r = results[ttype][dtype]
            print(f"\n{'='*60}")
            print(f"  {ttype} | {dtype}  (total: {r['total_time']:.0f} min, fitness: {r['fitness']:.2f})")
            print(f"{'='*60}")
            for i, (name, st, qt, dur, status) in enumerate(r["details"], 1):
                if status == "错过":
                    print(f"  {i:2d}. [错过] {name}")
                else:
                    print(f"  {i:2d}. {name:12s} | 排队{qt:2d}min | 游玩{dur:2d}min | 开始{st:5.0f}min")
