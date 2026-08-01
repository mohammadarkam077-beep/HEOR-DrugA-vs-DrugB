import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

class CostEffectivenessPlane:

    def __init__(self, results_file):
        self.results_file = results_file

    def load_results(self):
        """
        Load PSA simulation results.
        """

        return pd.read_csv(self.results_file)

    def plot(self):

        df = self.load_results()

        incremental_cost = df["Incremental Cost"]

        incremental_qalys = df["Incremental QALYs"]

        plt.figure(figsize=(8, 6))

        plt.scatter(
            incremental_cost,
            incremental_qalys,
            alpha=0.4,
            s=20,
            color="steelblue",
            edgecolors="black",
            linewidth=0.3,
            label="PSA Simulations"
        )

        mean_cost = incremental_cost.mean()
        mean_qaly = incremental_qalys.mean()

        plt.scatter(
            mean_cost,
            mean_qaly,
            color="red",
            marker="X",
            s=140,
            edgecolors="black",
            linewidth=1,
            label="Mean Result"
        )

        plt.axhline(
            y=0,
            color="black",
            linestyle="--"
        )

        plt.axvline(
            x=0,
            color="black",
            linestyle="--"
        )

        plt.xlabel(
            "Incremental Cost ($)",
            fontsize=12,
        )

        plt.ylabel(
            "Incremental QALYs",
            fontsize=12
        )

        plt.title(
            "Probabilistic Cost-Effectiveness Plane",
            fontsize=15,
            weight="bold"
            )   

        plt.grid(True)

        plt.xlim(
            -10000,
            incremental_cost.max() * 1.05
        )

        plt.ylim(
            -0.05,
            incremental_qalys.max() * 1.10
        )

        ax = plt.gca()

        ax.xaxis.set_major_formatter(
            StrMethodFormatter("${x:,.0f}")
        )

        # North-West (Upper Left)
        ax.text(
            0.03,
            0.97,
            "More Effective\nLess Costly\n(Dominant)",
            transform=ax.transAxes,
            fontsize=10,
            color="blue",
            fontweight="bold",
            va="top"
        )

        # North-East (Upper Right)
        ax.text(
            0.72,
            0.97,
            "More Effective\nMore Costly",
            transform=ax.transAxes,
            fontsize=10,
            color="darkgreen",
            fontweight="bold",
            va="top"
        )

        # South-West (Lower Left)
        ax.text(
            0.03,
            0.05,
            "Less Effective\nLess Costly",
            transform=ax.transAxes,
            fontsize=10,
            color="gray",
            fontweight="bold",
            va="bottom"
        )

        # South-East (Lower Right)
        ax.text(
            0.72,
            0.05,
            "Less Effective\nMore Costly\n(Dominated)",
            transform=ax.transAxes,
            fontsize=10,
            color="red",
            fontweight="bold",
            va="bottom"
        )

        plt.legend(
            loc="center right",
            frameon=True,
            fontsize=11
        )

        plt.savefig(
            "data/outputs/ce_plane.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.show()