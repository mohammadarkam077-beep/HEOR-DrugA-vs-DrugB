"""
parameter_mapping.py

Canonical parameter names for the HEOR model.

This module translates Excel parameter labels into
clean, standardized Python keys.

All downstream modules should ONLY use the canonical
keys defined here.
"""

KEY_MAPPING = {

    # ==========================================================
    # DECISION TREE PROBABILITIES
    # ==========================================================

    "P(Response | Drug A)": "drug_a_response_prob",
    "P(Response | Drug B)": "drug_b_response_prob",

    "P(Serious AE | Drug A)": "drug_a_serious_ae_prob",
    "P(Serious AE | Drug B)": "drug_b_serious_ae_prob",

    # ==========================================================
    # DECISION TREE COSTS
    # ==========================================================

    "Cost of Drug A (annual, £)": "drug_a_annual_cost",
    "Cost of Drug B (annual, £)": "drug_b_annual_cost",

    "Cost of managing Response (£)": "response_cost",
    "Cost of managing Non-Response (£)": "non_response_cost",
    "Cost of managing Serious AE (£)": "serious_ae_cost",

    # ==========================================================
    # DECISION TREE UTILITIES
    # ==========================================================

    "Utility: Response": "utility_response",
    "Utility: No Response": "utility_non_response",
    "Utility: Serious AE": "utility_serious_ae",

    # ==========================================================
    # MODEL SETTINGS
    # ==========================================================

    "Time horizon (years)": "time_horizon",

    "Cycle length (years)": "cycle_length",

    "Time horizon (cycles)": "num_cycles",

    "Discount rate — costs": "discount_cost",

    "Discount rate — QALYs": "discount_qaly",

    "Starting cohort size": "cohort_size",

    # ==========================================================
    # DRUG A TRANSITIONS
    # ==========================================================

    "Stable → Stable (Drug A)": "a_ss",
    "Stable → Progressed (Drug A)": "a_sp",
    "Stable → Palliative (Drug A)": "a_spal",
    "Stable → Dead (Drug A)": "a_sd",

    "Progressed → Progressed (Drug A)": "a_pp",
    "Progressed → Palliative (Drug A)": "a_ppal",
    "Progressed → Dead (Drug A)": "a_pd",

    "Palliative → Palliative (Drug A)": "a_palpal",
    "Palliative → Dead (Drug A)": "a_pald",

    "Dead → Dead": "dead_dead",

    # ==========================================================
    # DRUG B TRANSITIONS
    # ==========================================================

    "Stable → Stable (Drug B)": "b_ss",
    "Stable → Progressed (Drug B)": "b_sp",
    "Stable → Palliative (Drug B)": "b_spal",
    "Stable → Dead (Drug B)": "b_sd",

    "Progressed → Progressed (Drug B)": "b_pp",
    "Progressed → Palliative (Drug B)": "b_ppal",
    "Progressed → Dead (Drug B)": "b_pd",

    "Palliative → Palliative (Drug B)": "b_palpal",
    "Palliative → Dead (Drug B)": "b_pald",

    # ==========================================================
    # STATE COSTS
    # ==========================================================

    "Cost: Stable — Drug A (£/cycle)": "cost_stable_a",
    "Cost: Progressed — Drug A (£/cycle)": "cost_progressed_a",

    "Cost: Stable — Drug B (£/cycle)": "cost_stable_b",
    "Cost: Progressed — Drug B (£/cycle)": "cost_progressed_b",

    "Cost: Palliative (£/cycle)": "cost_palliative",
    "Cost: Dead (£/cycle)": "cost_dead",

    # ==========================================================
    # STATE UTILITIES
    # ==========================================================

    "Utility: Stable": "utility_stable",
    "Utility: Progressed": "utility_progressed",
    "Utility: Palliative": "utility_palliative",
    "Utility: Dead": "utility_dead",

    # ==========================================================
    # VALIDATION (Optional)
    # ==========================================================

    "Drug A: Stable row (must = 1.00)": "check_a_stable",
    "Drug A: Progressed row (must = 1.00)": "check_a_progressed",
    "Drug A: Palliative row (must = 1.00)": "check_a_palliative",

    "Drug B: Stable row (must = 1.00)": "check_b_stable",
    "Drug B: Progressed row (must = 1.00)": "check_b_progressed",
    "Drug B: Palliative row (must = 1.00)": "check_b_palliative",
}