"""
economics.py

Economic evaluation engine for the HEOR model.

Responsibilities
----------------
• Calculate total costs
• Calculate total QALYs
• Calculate life-years
• Apply discounting
"""

import numpy as np

from models.treatment_profile import TreatmentProfile


class EconomicsEngine:

    def __init__(
        self,
        trace: np.ndarray,
        parameters: dict,
        profile: TreatmentProfile,
    ):

        self.trace = trace
        self.p = parameters
        self.profile = profile

        self.costs = profile.costs
        self.utilities = profile.utilities

        self.discount_cost = self.p["discount_cost"]
        self.discount_qaly = self.p["discount_qaly"]

        self.cycle_length = self.p["cycle_length"]

    # --------------------------------------------------

    def discounted_cost_factor(self):

        cycles = np.arange(len(self.trace))

        return 1 / (
            (1 + self.discount_cost)
            ** (cycles * self.cycle_length)
        )

    # --------------------------------------------------

    def discounted_qaly_factor(self):

        cycles = np.arange(len(self.trace))

        return 1 / (
            (1 + self.discount_qaly)
            ** (cycles * self.cycle_length)
        )

    # --------------------------------------------------

    def calculate_costs(self):

        cost_vector = np.array([

            self.costs["stable"],

            self.costs["progressed"],

            self.costs["palliative"],

            self.costs["dead"]
        ])

        cycle_costs = self.trace @ cost_vector

        cycle_costs *= self.discounted_cost_factor()

        return cycle_costs

    # --------------------------------------------------

    def calculate_qalys(self):

        utility_vector = np.array([

            self.utilities["stable"],

            self.utilities["progressed"],

            self.utilities["palliative"],

            self.utilities["dead"]
        ])

        cycle_qalys = (
            self.trace
            @ utility_vector
        )

        cycle_qalys *= self.cycle_length

        cycle_qalys *= self.discounted_qaly_factor()

        return cycle_qalys

    # --------------------------------------------------

    def calculate_life_years(self):

        alive = (
            self.trace[:, 0]
            + self.trace[:, 1]
            + self.trace[:, 2]
        )

        return alive.sum() * self.cycle_length

    # --------------------------------------------------

    def summary(self):

        costs = self.calculate_costs()

        qalys = self.calculate_qalys()

        return {

            "Treatment": self.profile.name,

            "Total Cost": float(costs.sum()),

            "Total QALYs": float(qalys.sum()),

            "Life Years": float(
                self.calculate_life_years()
            ),

            "Cycle Costs": costs,

            "Cycle QALYs": qalys,
        }