import copy
from altair import value
from distro import name
from matplotlib.pylab import beta
import numpy as np
import pandas as pd
from sympy import beta

from analysis.model_runner import run_complete_model

class ProbabilisticSensitivityAnalysis:

    def __init__(
        self,
        parameters,
        distributions=None,
        n_simulations=1000,
        random_seed=42,
    ):
        """
        Parameters
        ----------
        parameters : dict
            Base model parameters.

        distributions : dict, optional
            Statistical distributions for PSA.
            (Will be implemented later.)

        n_simulations : int
            Number of Monte Carlo simulations.

        random_seed : int
            Random seed for reproducibility.
        """

        self.base_parameters = parameters

        self.distributions = distributions

        self.n_simulations = n_simulations

        self.random_seed = random_seed

        np.random.seed(random_seed)

    def sample_parameters(self):
        """
        Generate one random parameter set
        for a Monte Carlo simulation.
        """

        # Make a copy of the original parameters
        sampled = copy.deepcopy(self.base_parameters)

        # Loop through every parameter
        for name, value in sampled.items():

            # -----------------------------
            # COST PARAMETERS
            # -----------------------------
            if "cost" in name:

                #Skip negative or zero costs
                if value <= 0:
                    sampled[name] = value
                    continue

                sd = value * 0.20

                variance = sd ** 2

                shape = (value ** 2) / variance

                scale = variance / value

                sampled[name] = np.random.gamma(
                    shape,
                    scale
                )

            # -----------------------------
            # UTILITIES / PROBABILITIES
            # -----------------------------
            elif "utility" in name or "prob" in name:

                if value <= 0:
                    sampled[name] = value
                    continue

                if value >= 1:
                    sampled[name] = value
                    continue

                mean = value

                alpha = mean * 100
                beta = (1 - mean) * 100

                sampled[name] = np.random.beta(alpha, beta)

        return sampled

    def run_single_simulation(self):
        """
        Run one Monte Carlo simulation.
        """

        # ---------------------------------
        # Sample model parameters
        # ---------------------------------

        sampled_parameters = self.sample_parameters()

        # ---------------------------------
        # Run the complete HEOR model
        # ---------------------------------

        results = run_complete_model(
            sampled_parameters
        )

        # ---------------------------------
        # Return only the important outputs
        # ---------------------------------

        return {

            "Drug A Cost":
                results["drug_a"]["Total Cost"],

            "Drug B Cost":
                results["drug_b"]["Total Cost"],

            "Drug A QALYs":
                results["drug_a"]["Total QALYs"],

            "Drug B QALYs":
                results["drug_b"]["Total QALYs"],

            "Incremental Cost":
                results["icer"]["Incremental Cost"],

            "Incremental QALYs":
                results["icer"]["Incremental QALYs"],

            "ICER":
                results["icer"]["ICER"]

        }

    def run(self):
        """
        Run the complete probabilistic sensitivity analysis.
        """

        results = []

        print("=" * 60)
        print("RUNNING PROBABILISTIC SENSITIVITY ANALYSIS")
        print("=" * 60)

        for i in range(self.n_simulations):

            print(
                f"Running Simulation {i + 1}/{self.n_simulations}"
            )

            simulation_result = self.run_single_simulation()

            results.append(simulation_result)

        results_df = pd.DataFrame(results)

        results_df.to_csv(
        "data/outputs/psa_results.csv",
        index=False
        )

        print("=" * 60)
        print("PSA completed successfully.")
        print("Results saved to data/outputs/psa_results.csv")
        print("=" * 60)

        return results_df
        