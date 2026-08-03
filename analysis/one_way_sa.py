"""
analysis/one_way_sa.py

One-Way Sensitivity Analysis (OWSA)

Author: Mohammad Arkam
"""

import copy
import os
import pandas as pd

from analysis.model_runner import run_complete_model


class OneWaySensitivityAnalysis:
    """
    Performs deterministic one-way sensitivity analysis.

    Each parameter is varied independently while all
    remaining parameters stay fixed.
    """

    def __init__(
        self,
        base_parameters: dict,
        variation: float = 0.20,
    ):

        self.base_parameters = base_parameters
        self.variation = variation

    # ======================================================
    # VARY ONE PARAMETER
    # ======================================================

    def vary_parameter(
        self,
        parameter: str,
        multiplier: float,
    ) -> dict:

        parameters = copy.deepcopy(
            self.base_parameters
        )

        parameters[parameter] *= multiplier

        return parameters

    # ======================================================
    # ANALYZE ONE PARAMETER
    # ======================================================

    def analyze_parameter(
        self,
        parameter: str,
    ) -> dict:

        print(f"Running OWSA: {parameter}")

        base_value = self.base_parameters[
            parameter
        ]

        low_parameters = self.vary_parameter(
            parameter,
            1 - self.variation,
        )

        high_parameters = self.vary_parameter(
            parameter,
            1 + self.variation,
        )

        low_results = run_complete_model(
            low_parameters
        )

        high_results = run_complete_model(
            high_parameters
        )

        return {

            "Parameter": parameter,

            "Base Value": base_value,

            "Low Value":
                base_value * (1 - self.variation),

            "High Value":
                base_value * (1 + self.variation),

            "Low ICER":
                low_results["icer"]["ICER"],

            "High ICER":
                high_results["icer"]["ICER"],

        }

    # ======================================================
    # RUN COMPLETE OWSA
    # ======================================================

    def run(self) -> pd.DataFrame:
        print("NEW RUN FUNCTION IS EXECUTING")
        parameter_list = [

            "cost_stable_a",
            "cost_stable_b",

            "cost_progressed_a",
            "cost_progressed_b",

            "cost_palliative",
            "cost_dead",

            "utility_stable",
            "utility_progressed",
            "utility_palliative",
            "utility_dead",

            "drug_a_response_prob",
            "drug_b_response_prob",

            "drug_a_serious_ae_prob",
            "drug_b_serious_ae_prob",
        ]

        results = []

        for parameter in parameter_list:

            results.append(

                self.analyze_parameter(
                    parameter
                )

            )

        import os

        results_df = pd.DataFrame(results)

        os.makedirs("data/outputs", exist_ok=True)

        results_df.to_csv(
            "data/outputs/owsa_results.csv",
            index=False
        )

        print("=" * 60)
        print("OWSA completed successfully.")
        print("Results saved to data/outputs/owsa_results.csv")
        print("=" * 60)

        return results_df

    # ======================================================
    # EXPORT RESULTS
    # ======================================================

    @staticmethod
    def export_csv(
        dataframe,
        filename="data/outputs/owsa_results.csv",
    ):

        dataframe.to_csv(
            filename,
            index=False,
        )

        print()

        print("=" * 60)

        print(
            f"OWSA results exported to:\n{filename}"
        )

        print("=" * 60)