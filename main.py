"""
main.py

HEOR Drug A vs Drug B
Main execution file

Author: Mohammad Arkam
"""

from utils.excel_reader import ExcelReader
from models.parameter_loader import ParameterLoader
from reports.results_formatter import ResultsFormatter
from analysis.model_runner import run_complete_model
from analysis.one_way_sa import OneWaySensitivityAnalysis
from visualization.tornado_plot import TornadoPlot
from visualization.ce_plane_plot import CostEffectivenessPlane
from visualization.ceac_plot import CostEffectivenessAcceptabilityCurve
from visualization.budget_impact_plot import BudgetImpactPlot
from analysis.psa import ProbabilisticSensitivityAnalysis
from analysis.budget_impact import BudgetImpactAnalysis
from config.sensitivity_parameters import (
    SENSITIVITY_PARAMETERS,
)

# ======================================================
# LOAD EXCEL WORKBOOK
# ======================================================

print("=" * 60)
print("HEOR Drug A vs Drug B")
print("=" * 60)

excel = ExcelReader("data/input/HEOR_Model.xlsx")

print("\n✓ Workbook Loaded Successfully\n")

# ======================================================
# LOAD PARAMETERS
# ======================================================

print("Loading Parameters...")

df = excel.read_sheet("Parameters")

loader = ParameterLoader(df)

parameters = loader.validate()
print(parameters.keys())

# ======================================================
# RUN COMPLETE MODEL
# ======================================================

results = run_complete_model(parameters)

# ======================================================
# REPORT RESULTS
# ======================================================

print()

print("=" * 60)
print("RUNNING ONE-WAY SENSITIVITY ANALYSIS")
print("=" * 60)

owsa = OneWaySensitivityAnalysis(
    parameters
)

owsa_results = owsa.run()

print(owsa_results.columns)
print(owsa_results.head())

print(owsa_results)

owsa.export_csv(
    owsa_results
)

psa = ProbabilisticSensitivityAnalysis(
    parameters=parameters,
    n_simulations=1000,
    random_seed=42
)

psa_results = psa.run()

ce_plane = CostEffectivenessPlane(
    "data/outputs/psa_results.csv"
)

ce_plane.plot()

ceac = CostEffectivenessAcceptabilityCurve(
    "data/outputs/psa_results.csv"
)

ceac.plot()

# -----------------------------
# Budget Impact Analysis
# -----------------------------
from analysis.budget_impact import BudgetImpactAnalysis

bia = BudgetImpactAnalysis(
    results,
    parameters,
)

bia_results = bia.calculate()

print(bia_results)

budget_plot = BudgetImpactPlot(
    "data/outputs/budget_impact.csv"
)

budget_plot.treated_population_plot(
    save=True
)

# ======================================================
# TORNADO DIAGRAM
# ======================================================

tornado = TornadoPlot(
    dataframe=owsa_results,
    base_icer=results["icer"]["ICER"]
)

tornado.plot()

ResultsFormatter.section("DRUG A RESULTS")

ResultsFormatter.treatment_results(
    results["drug_a"]
)

ResultsFormatter.section("DRUG B RESULTS")

ResultsFormatter.treatment_results(
    results["drug_b"]
)

ResultsFormatter.icer_results(
    results["icer"]
)

ResultsFormatter.finished()