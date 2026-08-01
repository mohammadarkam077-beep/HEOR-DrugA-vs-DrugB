"""
markov.py

Core Markov cohort simulation engine.

Responsibilities
----------------
• Simulate cohort movement
• Produce cohort traces
• Calculate life-years

No Excel reading.
No cost calculations.
No utilities.
No ICERs.
"""

import numpy as np


class MarkovModel:

    def __init__(
        self,
        transition_matrix: np.ndarray,
        parameters: dict,
        initial_state=None,
    ):

        self.matrix = transition_matrix
        self.parameters = parameters

        self.num_cycles = int(parameters["num_cycles"])

        self.num_states = transition_matrix.shape[0]

        if initial_state is None:

            initial_state = np.array(
                [1.0, 0.0, 0.0, 0.0]
            )

        self.initial_state = initial_state

    # --------------------------------------------------
    # Cohort Simulation
    # --------------------------------------------------

    def run(self):

        trace = np.zeros(
            (
                self.num_cycles + 1,
                self.num_states
            )
        )

        trace[0] = self.initial_state

        for cycle in range(1, self.num_cycles + 1):

            trace[cycle] = (
                trace[cycle - 1]
                @ self.matrix
            )

        return trace

    # --------------------------------------------------
    # Life Years
    # --------------------------------------------------

    def life_years(self):

        trace = self.run()

        alive = (
            trace[:, 0]
            + trace[:, 1]
            + trace[:, 2]
        )

        return alive.sum() * self.parameters["cycle_length"]

    # --------------------------------------------------
    # State Occupancy
    # --------------------------------------------------

    def state_occupancy(self):

        trace = self.run()

        return {

            "Stable": trace[:, 0],

            "Progressed": trace[:, 1],

            "Palliative": trace[:, 2],

            "Dead": trace[:, 3],
        }

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    def summary(self):

        trace = self.run()

        return {

            "trace": trace,

            "life_years": self.life_years(),

            "state_occupancy": self.state_occupancy(),

            "cycles": self.num_cycles
        }