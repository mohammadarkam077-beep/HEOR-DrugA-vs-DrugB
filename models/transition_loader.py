"""
transition_loader.py

Builds validated Markov transition matrices using
canonical parameter names.

This module has NO dependency on Excel labels.
"""

import numpy as np


class TransitionLoader:
    """
    Builds transition matrices for Drug A and Drug B.
    """

    def __init__(self, parameters: dict):
        self.p = parameters

    # -----------------------------------------------------
    # Drug A
    # -----------------------------------------------------

    def drug_a_matrix(self):

        matrix = np.array([

            [
                self.p["a_ss"],
                self.p["a_sp"],
                self.p["a_spal"],
                self.p["a_sd"]
            ],

            [
                0.0,
                self.p["a_pp"],
                self.p["a_ppal"],
                self.p["a_pd"]
            ],

            [
                0.0,
                0.0,
                self.p["a_palpal"],
                self.p["a_pald"]
            ],

            [
                0.0,
                0.0,
                0.0,
                1.0
            ]

        ])

        self._validate(matrix, "Drug A")

        return matrix

    # -----------------------------------------------------
    # Drug B
    # -----------------------------------------------------

    def drug_b_matrix(self):

        matrix = np.array([

            [
                self.p["b_ss"],
                self.p["b_sp"],
                self.p["b_spal"],
                self.p["b_sd"]
            ],

            [
                0.0,
                self.p["b_pp"],
                self.p["b_ppal"],
                self.p["b_pd"]
            ],

            [
                0.0,
                0.0,
                self.p["b_palpal"],
                self.p["b_pald"]
            ],

            [
                0.0,
                0.0,
                0.0,
                1.0
            ]

        ])

        self._validate(matrix, "Drug B")

        return matrix

    # -----------------------------------------------------
    # Validation
    # -----------------------------------------------------

    @staticmethod
    def _validate(matrix, name):

        row_sums = matrix.sum(axis=1)

        if not np.allclose(row_sums, 1.0, atol=1e-8):
            raise ValueError(
                f"{name} transition matrix is invalid.\n"
                f"Row sums = {row_sums}"
            )

    # -----------------------------------------------------
    # Convenience
    # -----------------------------------------------------

    def get_transition_matrices(self):

        return {
            "Drug A": self.drug_a_matrix(),
            "Drug B": self.drug_b_matrix()
        }