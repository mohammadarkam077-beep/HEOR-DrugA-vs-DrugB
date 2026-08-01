"""
treatment_profile.py

Defines a treatment profile for a HEOR model.
"""

from dataclasses import dataclass


@dataclass
class TreatmentProfile:

    name: str

    costs: dict

    utilities: dict