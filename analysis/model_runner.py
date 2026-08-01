"""
analysis/model_runner.py

Runs the complete HEOR Cost-Effectiveness Model.

Author: Mohammad Arkam
"""

import inspect

from attrs import inspect

from models.markov import MarkovModel
from models.economics import EconomicsEngine
from models.transition_loader import TransitionLoader
from models.treatment_profile import TreatmentProfile
from models.icer import ICERCalculator


# ==========================================================
# RUN SINGLE TREATMENT
# ==========================================================

def run_treatment(
    transition_matrix,
    profile,
    parameters,
):
    """
    Runs one treatment through the Markov model and
    Economics engine.

    Parameters
    ----------
    transition_matrix : numpy.ndarray
    profile : TreatmentProfile
    parameters : dict

    Returns
    -------
    tuple
        (economics_results, trace)
    """

    # -----------------------------
    # Run Markov Model
    # -----------------------------

    markov = MarkovModel(
        transition_matrix=transition_matrix,
        parameters=parameters,
    )

    markov_results = markov.summary()

    trace = markov_results["trace"]

    # -----------------------------
    # Run Economics
    # -----------------------------

    economics = EconomicsEngine(
        trace=trace,
        parameters=parameters,
        profile=profile,
    )

    economics_results = economics.summary()

    return economics_results, trace


# ==========================================================
# RUN COMPLETE MODEL
# ==========================================================

def run_complete_model(parameters,
                       willingness_to_pay=30000,
):

    print("Function started")
    print(willingness_to_pay)
    """
    Runs the complete cost-effectiveness model.

    Workflow
    --------
    1. Create Treatment Profiles
    2. Build Transition Matrices
    3. Run Drug A
    4. Run Drug B
    5. Calculate ICER

    Parameters
    ----------
    parameters : dict

    Returns
    -------
    dict
    """

    # ======================================================
    # CREATE TREATMENT PROFILES
    # ======================================================

    drug_a_profile = TreatmentProfile(

        name="Drug A",

        costs={
            "stable": parameters["cost_stable_a"],
            "progressed": parameters["cost_progressed_a"],
            "palliative": parameters["cost_palliative"],
            "dead": parameters["cost_dead"],
        },

        utilities={
            "stable": parameters["utility_stable"],
            "progressed": parameters["utility_progressed"],
            "palliative": parameters["utility_palliative"],
            "dead": parameters["utility_dead"],
        },

    )

    drug_b_profile = TreatmentProfile(

        name="Drug B",

        costs={
            "stable": parameters["cost_stable_b"],
            "progressed": parameters["cost_progressed_b"],
            "palliative": parameters["cost_palliative"],
            "dead": parameters["cost_dead"],
        },

        utilities={
            "stable": parameters["utility_stable"],
            "progressed": parameters["utility_progressed"],
            "palliative": parameters["utility_palliative"],
            "dead": parameters["utility_dead"],
        },

    )

    # ======================================================
    # BUILD TRANSITION MATRICES
    # ======================================================

    transition = TransitionLoader(parameters)

    drug_a_matrix = transition.drug_a_matrix()

    drug_b_matrix = transition.drug_b_matrix()

    # ======================================================
    # RUN DRUG A
    # ======================================================

    results_a, trace_a = run_treatment(

        transition_matrix=drug_a_matrix,

        profile=drug_a_profile,

        parameters=parameters,

    )

    # ======================================================
    # RUN DRUG B
    # ======================================================

    results_b, trace_b = run_treatment(

        transition_matrix=drug_b_matrix,

        profile=drug_b_profile,

        parameters=parameters,

    )

    # ======================================================
    # ICER
    # ======================================================

    icer = ICERCalculator(

        intervention=results_a,

        comparator=results_b,

        willingness_to_pay=willingness_to_pay,

    )

    icer_results = icer.summary()

    # ======================================================
    # RETURN EVERYTHING
    # ======================================================

    return {

        "drug_a": results_a,

        "drug_b": results_b,

        "trace_a": trace_a,

        "trace_b": trace_b,

        "icer": icer_results,

    }

print("=" * 60)
print("MODEL RUNNER IMPORTED")
print("Signature =", run_complete_model.__signature__ if hasattr(run_complete_model, "__signature__") else "No __signature__")
print(inspect.signature(run_complete_model))
print("=" * 60)