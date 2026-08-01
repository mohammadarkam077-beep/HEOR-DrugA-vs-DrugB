"""
visualization/tornado_plot.py

Creates Tornado Diagram for One-Way Sensitivity Analysis.

Author: Mohammad Arkam
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DISPLAY_NAMES = {

    # ===========================
    # Costs
    # ===========================

    "cost_stable_a": "Stable Cost (Drug A)",
    "cost_stable_b": "Stable Cost (Drug B)",

    "cost_progressed_a": "Progressed Cost (Drug A)",
    "cost_progressed_b": "Progressed Cost (Drug B)",

    "cost_palliative": "Palliative Cost",
    "cost_dead": "Death Cost",

    # ===========================
    # Utilities
    # ===========================

    "utility_stable": "Stable Utility",
    "utility_progressed": "Progressed Utility",
    "utility_palliative": "Palliative Utility",
    "utility_dead": "Death Utility",

    # ===========================
    # Clinical Probabilities
    # ===========================

    "drug_a_response_prob": "Response Probability (Drug A)",
    "drug_b_response_prob": "Response Probability (Drug B)",

    "drug_a_serious_ae_prob": "Serious AE Probability (Drug A)",
    "drug_b_serious_ae_prob": "Serious AE Probability (Drug B)",
}

class TornadoPlot:
    """
    Creates Tornado Diagram from OWSA results.
    """

    def __init__(
        self,
        dataframe,
        base_icer,
    ):

        self.df = dataframe.copy()
        self.base_icer = base_icer

    # ======================================================
    # PREPARE DATA
    # ======================================================

    def prepare_data(self):

        self.df["Range"] = (
            self.df["High ICER"] -
            self.df["Low ICER"]
        ).abs()

        self.df = self.df.sort_values(
            by="Range",
            ascending=True,
        )

        self.df["Parameter"] = (
            self.df["Parameter"]
            .replace(DISPLAY_NAMES)
        )

    # ======================================================
    # CREATE PLOT
    # ======================================================

    def plot(
        self,
        save=False,
        filename="data/outputs/tornado_plot.png",
    ):

        self.prepare_data()

        base_icer = self.base_icer

        self.df["Left Distance"] = (
            base_icer - self.df["Low ICER"]
        )

        self.df["Right Distance"] = (
            self.df["High ICER"] - base_icer
        )

        fig, ax = plt.subplots(
            figsize=(10, 6)
        )

        # -------------------------
        # Left side (Low Value)
        # -------------------------

        ax.barh(
            self.df["Parameter"],
            self.df["Left Distance"],
            left=self.df["Low ICER"],
            color="steelblue",
            edgecolor="black",
            label="Low Value",
        )

        # -------------------------
        # Right side (High Value)
        # -------------------------

        ax.barh(
            self.df["Parameter"],
            self.df["Right Distance"],
            left=base_icer,
            color="darkorange",
            edgecolor="black",
            label="High Value",
        )

        # ------------------------------------
        # Base Case ICER
        # ------------------------------------

        base_icer = self.base_icer

        ax.axvline(
            x=base_icer,
            color="red",
            linestyle="--",
            linewidth=2,
            label=f"Base ICER = {base_icer:,.0f}"
        )

        ax.legend()

        ax.set_title(
            "One-Way Sensitivity Analysis\nTornado Diagram",
            fontsize=14,
            weight="bold",
        )

        ax.set_xlabel(
            "Incremental Cost-Effectiveness Ratio (ICER)"
        )

        ax.grid(
            axis="x",
            linestyle="--",
            alpha=0.4,
        )

        plt.tight_layout()

        if save:

            Path(filename).parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            plt.savefig(
                filename,
                dpi=300,
                bbox_inches="tight",
            )

            print()

            print("=" * 60)

            print(
                f"Tornado diagram saved to:\n{filename}"
            )

            print("=" * 60)

        return fig