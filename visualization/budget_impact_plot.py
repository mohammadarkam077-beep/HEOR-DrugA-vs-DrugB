import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter


class BudgetImpactPlot:

    def __init__(self, csv_file):

        self.df = pd.read_csv(csv_file)

    def combined_budget_plot(
        self,
        save=False,
        filename="data/outputs/budget_impact.png",
    ):

        fig, ax1 = plt.subplots(figsize=(10, 6))

        # Annual Budget Impact (Bars)
        ax1.bar(
            self.df["Year"],
            self.df["Incremental Budget Impact"],
            alpha=0.7,
            color="#4C78A8",
            label="Annual Budget Impact"
        )

        ax1.set_xlabel("Year")
        ax1.set_xticks(self.df["Year"])
        ax1.set_ylabel("Annual Budget Impact ($)")
        ax1.ticklabel_format(style="plain", axis="y")

        ax1.yaxis.set_major_formatter(
            FuncFormatter(lambda x, pos: f"${x/1e6:.0f}M")
        )

        ax1.grid(
            axis="y",
            linestyle="--",
            alpha=0.4
        )

        # Cumulative Budget Impact (Line)
        ax2 = ax1.twinx()

        ax2.plot(
            self.df["Year"],
            self.df["Cumulative Budget Impact"],
            linewidth=3,
            marker="o",
            markersize=8,
            color="#E45756",
            label="Cumulative Budget Impact"
        )

        ax2.set_ylabel("Cumulative Budget Impact ($)")

        ax2.yaxis.set_major_formatter(
            FuncFormatter(lambda x, pos: f"${x/1e6:.0f}M")
        )

        plt.title(
            "5-Year Budget Impact Analysis",
            fontsize=16,
            fontweight="bold"
        )

        fig.tight_layout()

        if save:
            plt.savefig(
                filename,
                dpi=300,
                bbox_inches="tight"
            )

        return fig

    # ======================================================
    # Annual Budget Trend
    # ======================================================

    def annual_budget_plot(
        self,
        save=False,
        filename="data/outputs/annual_budget.png",
    ):
        fig, ax = plt.subplots(
            figsize=(10,6)
        )

        ax.plot(

            self.df["Year"],

            self.df["Treatment Budget"],

            marker="o",

            linewidth=3,

            label="Treatment Budget",

        )

        ax.plot(

            self.df["Year"],

            self.df["Comparator Budget"],

            marker="s",

            linewidth=3,

            label="Comparator Budget",

        )

        ax.set_title(

            "Annual Budget Trend",

            fontsize=14,

            fontweight="bold",

        )

        ax.set_xlabel("Year")

        ax.set_ylabel("Budget ($)")

        ax.grid(

            linestyle="--",

            alpha=0.4,

        )

        ax.legend()

        ax.yaxis.set_major_formatter(

            FuncFormatter(

                lambda x, pos: f"${x/1e6:.0f}M"

            )

        )

        plt.tight_layout()

        if save:

            plt.savefig(

                filename,

                dpi=300,

                bbox_inches="tight",

            )

        return fig

    # ======================================================
    # Incremental Budget Impact
    # ======================================================

    def incremental_budget_plot(
        self,
        save=False,
        filename="data/outputs/incremental_budget.png",
    ):   
        fig, ax = plt.subplots(
            figsize=(10,6)
        )

        ax.bar(

            self.df["Year"],

            self.df["Incremental Budget Impact"],

            color="#4C78A8",

            edgecolor="black",

        )

        ax.set_title(

            "Annual Incremental Budget Impact",

            fontsize=14,

            fontweight="bold",

        )

        ax.set_xlabel("Year")

        ax.set_ylabel("Incremental Budget ($)")

        ax.yaxis.set_major_formatter(

            FuncFormatter(

                lambda x, pos: f"${x/1e6:.0f}M"

            )

        )

        ax.grid(

            axis="y",

            linestyle="--",

            alpha=0.4,

        )

        for bar in ax.patches:

            ax.text(

                bar.get_x() + bar.get_width()/2,

                bar.get_height(),

                f"${bar.get_height()/1e6:.1f}M",

                ha="center",

                    va="bottom",

                    fontsize=9,

                )

            plt.tight_layout()

            if save:

                plt.savefig(

                    filename,

                    dpi=300,

                    bbox_inches="tight",

                )

            return fig

    # ======================================================
    # Cumulative Budget Impact
    # ======================================================

    def cumulative_budget_plot(
        self,
        save=False,
        filename="data/outputs/cumulative_budget.png",
    ):
        fig, ax = plt.subplots(
                figsize=(10, 6)
            )

        ax.plot(

            self.df["Year"],

            self.df["Cumulative Budget Impact"],

            linewidth=3,

            marker="o",

            markersize=8,

            color="#E45756",

            label="Cumulative Budget Impact",

        )

        ax.fill_between(

            self.df["Year"],

            self.df["Cumulative Budget Impact"],

            color="#E45756",

            alpha=0.20,

        )

        ax.set_title(

            "Cumulative Budget Impact",

            fontsize=14,

            fontweight="bold",

        )

        ax.set_xlabel("Year")

        ax.set_ylabel("Cumulative Budget ($)")

        ax.yaxis.set_major_formatter(

            FuncFormatter(

                lambda x, pos: f"${x/1e6:.0f}M"

            )

        )

        ax.grid(

                    linestyle="--",

                    alpha=0.4,

                )

        for x, y in zip(

            self.df["Year"],

            self.df["Cumulative Budget Impact"],

        ):

            ax.text(

                x,

                y,

                f"${y/1e6:.1f}M",

                ha="center",

                va="bottom",

                fontsize=9,

            )

        ax.legend()

        plt.tight_layout()

        if save:

            plt.savefig(

                filename,

                dpi=300,

                bbox_inches="tight",

            )

        return fig

    # ======================================================
    # Treated Population Plot
    # ======================================================

    def treated_population_plot(
            self,
            save=False,
            filename="data/outputs/treated_population.png",
        ):
            fig, ax = plt.subplots(
                figsize=(10,6)
            )

            ax.plot(

                self.df["Year"],

                self.df["Treated Patients"],

                linewidth=3,

                marker="o",

                markersize=8,

                color="#2CA02C",

                label="Treated Patients",

            )

            ax.fill_between(

                self.df["Year"],

                self.df["Treated Patients"],

                alpha=0.25,

                color="#2CA02C",

            )

            ax.set_title(

                "Projected Treated Population",

                fontsize=14,

                fontweight="bold",

            )

            ax.set_xlabel("Year")

            ax.set_ylabel("Number of Patients")

            ax.set_xticks(
                self.df["Year"]
            )

            ax.yaxis.set_major_formatter(

                FuncFormatter(

                    lambda x, pos: f"{int(x):,}"

                )

            )

            for x, y in zip(

                self.df["Year"],

                self.df["Treated Patients"],

            ):

                ax.text(

                    x,

                    y,

                    f"{int(y):,}",

                    ha="center",

                    va="bottom",

                    fontsize=9,

                )

                ax.grid(

                    linestyle="--",

                    alpha=0.4,

                )

                ax.legend()

                plt.tight_layout()

                if save:

                    plt.savefig(

                        filename,

                        dpi=300,

                        bbox_inches="tight",

                    )

                return fig

 

                

                