import pandas as pd
import matplotlib.pyplot as plt

class BudgetImpactAnalysis:

    def __init__(
        self,
        results,
        parameters,
        market_share_schedule=None,
        population_growth=0.02,
        bia_years=5
    ):

        self.results = results
        self.parameters = parameters

        if market_share_schedule is None:
            market_share_schedule = [
                0.10,
                0.20,
                0.35,
                0.50,
                0.60
            ]

        self.market_share_schedule = market_share_schedule
        self.population_growth = population_growth
        self.bia_years = bia_years

    def calculate(self):

        treatment_cost = self.results["drug_a"]["Total Cost"]

        comparator_cost = self.results["drug_b"]["Total Cost"]

        eligible_population = self.parameters["cohort_size"]

        results = []

        current_population = eligible_population

        for year in range(1, self.bia_years + 1):
            market_share = self.market_share_schedule[year - 1]

            treated_patients = round(
            current_population
            * market_share
            )

            treatment_budget = (
                treated_patients
                * treatment_cost
            )

            comparator_budget = (
                treated_patients
                * comparator_cost
            )

            incremental_budget = (
                treatment_budget
                - comparator_budget
            )

            results.append(
                {
                    "Year": year,
                    "Eligible Population": current_population,
                    "Market Share": market_share,
                    "Treated Patients": treated_patients,
                    "Treatment Budget": treatment_budget,
                    "Comparator Budget": comparator_budget,
                    "Incremental Budget Impact": incremental_budget,
                }
            )

            current_population *= (1 + self.population_growth)

        df = pd.DataFrame(results)

        df["Total Annual Budget"] = (

            df["Treatment Budget"]

            +

            df["Comparator Budget"]

        )

        df["Budget Per Patient"] = (

            df["Treatment Budget"]

            /

            df["Treated Patients"]

        )

        df["Cumulative Budget Impact"] = (
            df["Incremental Budget Impact"].cumsum()
        )

        df.to_csv(
            "data/outputs/budget_impact.csv",
            index=False
        )

        return df

    
        