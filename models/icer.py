"""
icer.py

Incremental Cost-Effectiveness Ratio (ICER) Calculator.
"""

import numpy as np


class ICERCalculator:

    def __init__(
        self,
        intervention: dict,
        comparator: dict,
        willingness_to_pay: float = 30000,
    ):

        self.intervention = intervention
        self.comparator = comparator
        self.wtp = willingness_to_pay

    # --------------------------------------------------

    def incremental_cost(self):

        return (
            self.intervention["Total Cost"]
            -
            self.comparator["Total Cost"]
        )

    # --------------------------------------------------

    def incremental_qaly(self):

        return (
            self.intervention["Total QALYs"]
            -
            self.comparator["Total QALYs"]
        )

    # --------------------------------------------------

    def calculate_icer(self):

        delta_qaly = self.incremental_qaly()

        if np.isclose(delta_qaly, 0):
            return np.inf

        return self.incremental_cost() / delta_qaly

    # --------------------------------------------------

    def decision(self):

        icer = self.calculate_icer()

        if np.isinf(icer):
            return "Dominated / Undefined"

        if icer <= self.wtp:
            return "Cost-effective"

        return "Not Cost-effective"

    # --------------------------------------------------

    def summary(self):

        return {

            "Intervention":
                self.intervention["Treatment"],

            "Comparator":
                self.comparator["Treatment"],

            "Incremental Cost":
                self.incremental_cost(),

            "Incremental QALYs":
                self.incremental_qaly(),

            "ICER":
                self.calculate_icer(),

            "WTP Threshold":
                self.wtp,

            "Decision":
                self.decision(),

        }