# 📊 Health Economics & Outcomes Research (HEOR): Comparative Cost-Effectiveness of Drug A vs. Drug B

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.9%2B-brightgreen)](https://www.python.org/)
[![R Version](https://img.shields.io/badge/R-4.2%2B-blue)](https://www.r-project.org/)
[![Topic: HEOR](https://img.shields.io/badge/Domain-HEOR%20%2F%20CEA-orange)](#)

## 📌 Executive Summary

This repository contains decision-analytic economic models and quantitative tools developed for **Health Economics and Outcomes Research (HEOR)**. The primary objective is to evaluate the long-term clinical and economic tradeoffs between **Drug A** (e.g., standard of care / comparator) and **Drug B** (e.g., novel therapeutic intervention).

Using decision trees, cohort Markov state-transition models, and partitioned survival models (PSM), this project simulates health state progressions, healthcare resource utilization, quality-adjusted life years (QALYs), total direct medical costs, and **Incremental Cost-Effectiveness Ratios (ICERs)**.

---

## 🎯 Key Research Objectives

1. **Base-Case Cost-Effectiveness Analysis (CEA) & Cost-Utility Analysis (CUA)**:
   - Compute total lifetime/time-horizon healthcare costs for both arms.
   - Estimate clinical outcomes measured in **Life Years (LYs)** and **Quality-Adjusted Life Years (QALYs)**.
   - Calculate the **Incremental Cost-Effectiveness Ratio (ICER)** and **Net Monetary Benefit (NMB)**.
2. **Deterministic Sensitivity Analysis (DSA)**:
   - Identify key drivers of cost-effectiveness via One-Way Sensitivity Analysis (OWSA) and generate Tornado Diagrams.
3. **Probabilistic Sensitivity Analysis (PSA)**:
   - Account for joint parameter uncertainty via Monte Carlo simulation ($N=10,000$ iterations).
   - Generate Cost-Effectiveness Planes and Cost-Effectiveness Acceptability Curves (CEAC) against Willingness-to-Pay (WTP) thresholds (e.g., $50,000 / $100,000 per QALY).

---

## 📁 Repository Structure

```text
HEOR-DrugA-vs-DrugB/
├── models/                      # Decision analytic & statistical models
│   ├── markov_model.py          # Cohort Markov State-Transition Model
│   ├── decision_tree.py         # Decision Tree structure for acute/short-term models
│   ├── partitioned_survival.py  # Partitioned Survival Model (PFS / OS curves)
│   └── psa_simulation.py        # Probabilistic Sensitivity Analysis pipeline
├── data/                        # Model inputs, transitions, costs, & utility weights
│   ├── clinical_inputs.csv      # Transition probabilities, HRs, event rates
│   ├── utility_weights.csv      # EQ-5D/HUI state utilities & disutilities
│   └── unit_costs.csv           # Drug costs, administration, & adverse event costs
├── notebooks/                   # Interactive analysis & visualization notebooks
│   ├── 01_base_case_analysis.ipynb
│   ├── 02_dsa_tornado_plots.ipynb
│   └── 03_psa_ceac_curves.ipynb
├── outputs/                     # Generated results, figures, and summaries
│   ├── figures/                 # CE Plane, CEAC, Tornado plots
│   └── tables/                  # Summary CEA matrix tables
├── docs/                        # Model documentation & parameter source references
├── requirements.txt             # Python dependencies
└── README.md                    # Project documentation


  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{[https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB](https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB)}}
}
Maintained by @mohammadarkam077-beep
