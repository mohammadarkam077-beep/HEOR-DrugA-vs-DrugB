"""
results_formatter.py

Formats HEOR model results for console output.
"""

from typing import Dict


class ResultsFormatter:

    WIDTH = 60

    @staticmethod
    def line():

        print("=" * ResultsFormatter.WIDTH)

    @staticmethod
    def section(title: str):

        print()
        ResultsFormatter.line()
        print(title.center(ResultsFormatter.WIDTH))
        ResultsFormatter.line()

    @staticmethod
    def treatment_results(results: Dict):

        print(f"\nTreatment : {results['Treatment']}")
        print("-" * ResultsFormatter.WIDTH)

        print(
            f"{'Total Cost':<30}"
            f"{results['Total Cost']:>15,.2f}"
        )

        print(
            f"{'Total QALYs':<30}"
            f"{results['Total QALYs']:>15.4f}"
        )

        print(
            f"{'Life Years':<30}"
            f"{results['Life Years']:>15.4f}"
        )

    @staticmethod
    def icer_results(results: Dict):

        ResultsFormatter.section(
            "INCREMENTAL COST-EFFECTIVENESS ANALYSIS"
        )

        print(
            f"{'Intervention':<30}"
            f"{results['Intervention']}"
        )

        print(
            f"{'Comparator':<30}"
            f"{results['Comparator']}"
        )

        print(
            f"{'Incremental Cost':<30}"
            f"{results['Incremental Cost']:>15,.2f}"
        )

        print(
            f"{'Incremental QALYs':<30}"
            f"{results['Incremental QALYs']:>15.4f}"
        )

        print(
            f"{'ICER':<30}"
            f"{results['ICER']:>15,.2f}"
        )

        print(
            f"{'WTP Threshold':<30}"
            f"{results['WTP Threshold']:>15,.2f}"
        )

        print(
            f"{'Decision':<30}"
            f"{results['Decision']}"
        )

    @staticmethod
    def finished():

        print()
        ResultsFormatter.line()
        print("MARKOV SIMULATION COMPLETED".center(60))
        ResultsFormatter.line()