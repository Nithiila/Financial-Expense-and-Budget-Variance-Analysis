"""Shared Matplotlib styling for synthetic financial figures."""

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.ticker import StrMethodFormatter

ACTUAL = "#176B75"
BUDGET = "#9BA8B3"
OVER = "#B44B46"
UNDER = "#2E8064"


def money_axis(axis, orientation="x"):
    formatter = StrMethodFormatter("{x:,.0f}")
    if orientation == "x":
        axis.xaxis.set_major_formatter(formatter)
        axis.set_xlabel("Amount in reporting currency")
        axis.grid(axis="x", alpha=0.22)
    else:
        axis.yaxis.set_major_formatter(formatter)
        axis.set_ylabel("Amount in reporting currency")
        axis.grid(axis="y", alpha=0.22)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)


def finish_figure(figure, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(figure)
    return path
