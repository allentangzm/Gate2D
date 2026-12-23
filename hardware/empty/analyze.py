"""Reproduce descriptive results from the published video estimates."""
import csv
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / "endpoints.csv").open() as source:
    rows = list(csv.DictReader(source))
assert [row["trial"] for row in rows] == [f"P{i}" for i in range(46, 61)]
assert [row["trial"] for row in rows if row["selection"] == "supplementary"] == ["P46"]
for i, row in enumerate(rows):
    assert int(row["block"]) == i // 3 + 1
    distance = math.hypot(float(row["x_cm"]) - 240, float(row["y_cm"]) - 40)
    assert abs(distance - float(row["error_cm"])) < 0.013  # rounded coordinates and distances

def rmse(group, column="error_cm"):
    return math.sqrt(statistics.mean(float(row[column]) ** 2 for row in group))

def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4.6))
    print("Route   N   RMSE   Later   Blocks2-5   MeanLeft   LeftCount (cm except counts)")
    for i, (route, color) in enumerate(zip(("early", "late", "direct"),
                                           ("#b74b25", "#007765", "#345aa1"))):
        group = [r for r in rows if r["route"] == route]
        assert [r["block"] for r in group] == list("12345")
        left = [float(r["y_cm"]) - 40 for r in group]
        print(f"{route:7} 5   {rmse(group):5.2f}  {rmse(group,'later_error_cm'):5.2f}"
              f"     {rmse(group[1:]):5.2f}       {statistics.mean(left):5.2f}       {sum(y>0 for y in left)}")
        for j, r in enumerate(group):
            ax.scatter(float(r["error_cm"]), 2-i+(2-j)*.115, s=75,
                       facecolors="white" if r["selection"]=="supplementary" else color,
                       edgecolors=color, linewidths=1.8, zorder=3)
        ax.scatter(rmse(group), 2-i, marker="D", s=65, color="#172536", zorder=4)
    ax.annotate("P46 repeat", (62.66, 2.23), xytext=(-10,-4),
                textcoords="offset points", ha="right", color="#923d20")
    ax.set(yticks=[2,1,0], yticklabels=["Early","Late","Direct"], xlim=(0,68),
           ylim=(-.53,2.53), xlabel="Distance from target (cm)")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color="#dfe6ee")
    ax.set_title("Endpoint error in 15 selected D1 recordings", loc="left",
                 fontsize=16, fontweight="bold", pad=30)
    ax.text(0,1.035,"Circles show blocks 1–5 from top to bottom within each route. Diamonds show RMSE.",
            transform=ax.transAxes, fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / "errors.png", dpi=180)

if __name__ == "__main__":
    main()
