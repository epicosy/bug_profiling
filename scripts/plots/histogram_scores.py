import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns


ROOT_PATH = Path(__file__).resolve().parents[2]
SCORES_PATH = ROOT_PATH / "results" / "acceptability_scores.json"
FIGURE_PATH = ROOT_PATH / "figures" / "histogram_acceptability_scores.png"
THRESHOLD = 0.5
BIN_WIDTH = 0.05
BAR_COLOR = "#105C2B"
THRESHOLD_LINE_COLOR = "#DC2626"
THRESHOLD_LINE_X = THRESHOLD - BIN_WIDTH / 2

sns.set_theme()


def create_histogram(scores):
    values = list(scores.values())
    if values:
        bin_start = min(0, math.floor(min(values) / BIN_WIDTH) * BIN_WIDTH)
        bin_end = max(1, math.ceil(max(values) / BIN_WIDTH) * BIN_WIDTH)
    else:
        bin_start = 0
        bin_end = 1
    bin_count = round((bin_end - bin_start) / BIN_WIDTH)
    bin_centers = [round(bin_start + index * BIN_WIDTH, 10) for index in range(bin_count + 1)]
    bin_edges = [round(center - BIN_WIDTH / 2, 10) for center in bin_centers]
    bin_edges.append(round(bin_centers[-1] + BIN_WIDTH / 2, 10))

    figure, axis = plt.subplots(figsize=(10, 3))
    axis.hist(values, bins=bin_edges, color=BAR_COLOR, rwidth=0.9, alpha=0.75)
    axis.set_xticks(bin_centers)
    axis.axvline(THRESHOLD_LINE_X, color=THRESHOLD_LINE_COLOR, linestyle="--", linewidth=2.5)

    summary = summarize_scores(scores)
    label_y = 0.65
    label_x_offset = BIN_WIDTH / 2

    axis.text(THRESHOLD_LINE_X - label_x_offset, label_y,
              f"score < {THRESHOLD}\n{summary['below_count']} ({summary['below_percentage']:.2f}%)", fontweight="bold",
              ha="right", va="center", transform=axis.get_xaxis_transform(), color=THRESHOLD_LINE_COLOR,
              fontsize=plt.rcParams["axes.labelsize"] + 3)
    axis.text(THRESHOLD_LINE_X + label_x_offset, label_y,
              f"score >= {THRESHOLD}\n{summary['above_count']} ({summary['above_percentage']:.2f}%)", fontweight="bold",
              ha="left", va="center", transform=axis.get_xaxis_transform(), color=THRESHOLD_LINE_COLOR,
              fontsize=plt.rcParams["axes.labelsize"] + 3)
    axis.set_xlabel("Acceptability score", fontsize=plt.rcParams["axes.labelsize"] + 3)
    axis.set_ylabel("Counts", fontsize=plt.rcParams["axes.labelsize"] + 3)

    return figure, axis


def create_scatter_plot(scores):
    return create_histogram(scores)


def print_summary(scores):
    summary = summarize_scores(scores)

    print(f"Total entries: {summary['total']}")
    print(f"Below {THRESHOLD}: {summary['below_count']} ({summary['below_percentage']:.2f}%)")
    print(f"Above {THRESHOLD}: {summary['above_count']} ({summary['above_percentage']:.2f}%)")
    print(f"Equal to {THRESHOLD}: {summary['equal_count']} ({summary['equal_percentage']:.2f}%)")


def summarize_scores(scores):
    total = len(scores)
    below_count = sum(score < THRESHOLD for score in scores.values())
    above_count = sum(score > THRESHOLD for score in scores.values())
    equal_count = sum(score == THRESHOLD for score in scores.values())

    def percentage(count: int) -> float:
        return count / total * 100 if total else 0.0

    return {
        "total": total,
        "below_count": below_count,
        "below_percentage": percentage(below_count),
        "above_count": above_count,
        "above_percentage": percentage(above_count),
        "equal_count": equal_count,
        "equal_percentage": percentage(equal_count),
    }


def main():
    with SCORES_PATH.open(encoding="utf-8") as scores_file:
        scores = json.load(scores_file)

    print_summary(scores)
    figure, _ = create_histogram(scores)
    figure.tight_layout()
    figure.savefig(FIGURE_PATH, dpi=300, bbox_inches="tight")
    plt.close(figure)


if __name__ == "__main__":
    main()