"""
excel_reader.py
----------------
Utility functions for reading the HEOR Excel model.

Author: Mohammad Arkam
Project: HEOR Drug A vs Drug B
"""

from pathlib import Path
import pandas as pd


class ExcelReader:
    """
    Reads the HEOR Excel workbook.

    Attributes
    ----------
    file_path : Path
        Path to Excel workbook
    """

    def __init__(self, file_path):
        self.file_path = Path(file_path)

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Excel file not found:\n{self.file_path}"
            )

        self.workbook = pd.ExcelFile(self.file_path)

    def get_sheet_names(self):
        """
        Returns all sheet names.
        """

        return self.workbook.sheet_names

    def read_sheet(self, sheet_name):
        """
        Read any worksheet.
        """

        return pd.read_excel(
            self.file_path,
            sheet_name=sheet_name,
            header=1
        )

    def read_all(self):
        """
        Returns all worksheets as dictionary.
        """

        sheets = {}

        for sheet in self.workbook.sheet_names:
            sheets[sheet] = pd.read_excel(
                self.file_path,
                sheet_name=sheet
            )

        return sheets