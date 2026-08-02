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

⚙️ Model Framework & Methodology1. Model StructureStates: Progression-Free / Stable, Progressed / Unstable, and Deceased.Cycle Length: 1 Month (or 1 Year depending on clinical progression speed).Time Horizon: Lifetime (e.g., 30–40 years) or 10-year horizon.Discount Rate: $3.0\%$ annually for both costs and health outcomes (adjustable per regional guidelines, e.g., NICE, CADTH, ICER-US).2. Key Input ParametersParameter CategorySource / DescriptionDistribution (PSA)Efficacy (Hazard Ratios)Clinical Trials / Network Meta-Analysis (NMA)LognormalTransition ProbabilitiesParametric Survival Curves (Weibull, Gamma, Log-Logistic)Beta / DirichletHealth State UtilitiesLiterature / EQ-5D valuation setsBetaDirect Medical CostsWholesale Acquisition Cost (WAC), RED BOOK, Medicare Fee SchedulesGamma🚀 Getting StartedPrerequisitesEnsure you have Python 3.9+ (or R 4.2+) installed on your machine.InstallationClone the repository:Bashgit clone [https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB.git](https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB.git)
cd HEOR-DrugA-vs-DrugB
Set up a virtual environment:Bashpython -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate
Install required dependencies:Bashpip install -r requirements.txt
💻 Usage & Execution1. Running the Base-Case AnalysisTo execute the deterministic cohort model and calculate ICER and NMB:Bashpython models/markov_model.py --run base-case
2. Running Deterministic Sensitivity Analysis (DSA)To generate One-Way Sensitivity Analysis parameters for the Tornado Diagram:Bashpython models/dsa_analysis.py --variation 0.20
3. Running Probabilistic Sensitivity Analysis (PSA)To run a 10,000-iteration Monte Carlo simulation:Bashpython models/psa_simulation.py --iterations 10000 --seed 42
📊 Sample Outputs & VisualizationsUpon completing the execution pipeline, outputs are automatically exported to the outputs/ folder:Cost-Effectiveness Matrix:$$\text{ICER} = \frac{\text{Cost}_{\text{Drug B}} - \text{Cost}_{\text{Drug A}}}{\text{QALY}_{\text{Drug B}} - \text{QALY}_{\text{Drug A}}}$$Cost-Effectiveness Acceptability Curve (CEAC): Evaluates the probability of Drug B being cost-effective across a range of Willingness-To-Pay (WTP) thresholds ($0 to $150,000 / QALY).Tornado Diagram: Ranks input parameters by their impact on the ICER.🛠️ Built WithPython / R - Core execution languagePandas & NumPy - Data manipulation & vectorizationSciPy - Parametric distributions & Monte Carlo simulationMatplotlib & Seaborn - HEOR visualizations (CE Plane, CEAC, Tornado plots)📚 References & GuidelinesThis model was built adhering to health economics decision-modeling best practices:ISPOR-SMDM Joint Task Force on Good Modeling Practices.CHEERS 2022 Statement (Consolidated Health Economic Evaluation Reporting Standards).NICE / ICER Guidelines for Economic Evaluation.📝 License & CitationDistributed under the MIT License. See LICENSE for more details.If you use or reference this codebase in your academic research or economic evaluations, please cite:Code snippet@misc{Arkam2026HEOR,
  author = {Mohammad Arkam},
  title = {HEOR Economic Evaluation: Drug A vs. Drug B},
  year = {2026},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{[https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB](https://github.com/mohammadarkam077-beep/HEOR-DrugA-vs-DrugB)}}
}
Maintained by @mohammadarkam077-beep
