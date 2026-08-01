import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

class CostEffectivenessAcceptabilityCurve:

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

        wtp_values = np.arange(
            0,
            200001,
            1000
        )

        probabilities = []

        for wtp in wtp_values:
            nmb = (
                incremental_qalys * wtp
            - incremental_cost
            )

            probability = np.mean(nmb > 0)

            probabilities.append(probability)

        plt.figure(figsize=(10, 6))
        plt.plot(
            wtp_values,
            probabilities,
            color="darkblue",
            linewidth=3,
            label="Probability Cost-Effective"
        )

        plt.title(
            "Cost-Effectiveness Acceptability Curve",
            fontsize=15,
            weight="bold"
        )

        plt.xlabel(
            "Willingness-to-Pay Threshold ($)",
            fontsize=13
        )

        plt.ylabel(
            "Probability Cost-Effective",
            fontsize=13
        )

        # Set y-axis limits
        plt.ylim(0, 1)

        # Add grid
        plt.grid(
            linestyle="--",
            alpha=0.6
        )

        # Show legend
        plt.legend()

        plt.tight_layout()

        # Save figure
        plt.savefig(
            "data/outputs/ceac.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.gca().xaxis.set_major_formatter(
            StrMethodFormatter('{x:,.0f}')
        )

        # Display figure
        plt.show()
