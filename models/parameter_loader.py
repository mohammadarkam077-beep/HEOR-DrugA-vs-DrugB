"""
parameter_loader.py

Loads and standardizes model parameters from the Excel
Parameters sheet.

Output:
    Dictionary with canonical parameter names.
"""

import pandas as pd

from models.parameter_mapping import KEY_MAPPING


class ParameterLoader:
    """
    Loads parameters from the Parameters worksheet and
    converts Excel labels into canonical Python keys.
    """

    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()

    # ---------------------------------------------------------
    # Clean DataFrame
    # ---------------------------------------------------------

    def clean_dataframe(self):
        """
        Removes blank rows and trims whitespace.
        """
        # Standardize column names
        self.df.columns = (
            self.df.columns
            .str.strip()
            .str.upper()
        )

        self.df = self.df.dropna(subset=["PARAMETER"])

        self.df["PARAMETER"] = (
            self.df["PARAMETER"]
            .astype(str)
            .str.strip()
        )

        return self.df

    # ---------------------------------------------------------
    # Convert Excel labels to canonical names
    # ---------------------------------------------------------

    def to_dictionary(self):
        """
        Returns a dictionary of standardized parameters.

        Example:
            {
                "discount_cost": 0.035,
                "cost_stable_a": 5000,
                "utility_stable": 0.82,
                ...
            }
        """

        self.clean_dataframe()

        parameters = {}
        missing_mapping = []

        for _, row in self.df.iterrows():

            excel_name = row["PARAMETER"]
            value = row["VALUE"]

            # Skip separator/header rows
            if excel_name.startswith("="):
                continue

            if excel_name not in KEY_MAPPING:
                missing_mapping.append(excel_name)
                continue

            canonical_name = KEY_MAPPING[excel_name]
            parameters[canonical_name] = value

        if missing_mapping:
            print("\nWARNING: Unmapped Excel parameters found:\n")

            for item in missing_mapping:
                print(f"  - {item}")

        return parameters

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    def validate(self):

        params = self.to_dictionary()

        missing = []

        for excel_name, canonical in KEY_MAPPING.items():

            if canonical not in params:
                missing.append(excel_name)

        if missing:

            raise ValueError(
                "\nMissing required parameters:\n"
                + "\n".join(f" - {m}" for m in missing)
            )

        print("✓ Parameter validation passed.")

        return params