"""Pytest suite for agent/tools.py in HEOR-DrugA-vs-DrugB.

Place this file at: tests/test_agent_tools.py

Run unit tests (fast, mocked, CI-safe):
    pytest tests/test_agent_tools.py -m "not integration"

Run full suite including live HEOR_Model.xlsx integration checks:
    pytest tests/test_agent_tools.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from agent import tools

SAMPLE_PARAMS = {
    "drug_a_cost": 10000.0,
    "drug_b_cost": 25000.0,
    "drug_a_qaly": 4.0,
    "drug_b_qaly": 4.4,
    "discount_rate": 0.03,
}


def _fake_complete_model(params: dict[str, Any]) -> dict[str, Any]:
    """Deterministic stub mimicking analysis.model_runner.run_complete_model."""
    cost_a = float(params["drug_a_cost"])
    cost_b = float(params["drug_b_cost"])
    qaly_a = float(params["drug_a_qaly"])
    qaly_b = float(params["drug_b_qaly"])
    inc_cost = cost_b - cost_a
    inc_qaly = qaly_b - qaly_a
    icer = inc_cost / inc_qaly if inc_qaly != 0 else float("inf")
    return {
        "drug_a": {"Total_Cost": cost_a, "Total_QALY": qaly_a},
        "drug_b": {"Total_Cost": cost_b, "Total_QALY": qaly_b},
        "icer": {
            "Incremental_Cost": inc_cost,
            "Incremental_QALY": round(inc_qaly, 4),
            "ICER": round(icer, 2),
        },
    }


class _FakeOWSA:
    def __init__(self, params: dict[str, Any]) -> None:
        self.params = params

    def run(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {"Parameter": "drug_b_cost", "Low_ICER": 25000.0, "High_ICER": 55000.0, "Range": 30000.0},
                {"Parameter": "drug_b_qaly", "Low_ICER": 30000.0, "High_ICER": 50000.0, "Range": 20000.0},
                {"Parameter": "discount_rate", "Low_ICER": 35000.0, "High_ICER": 40000.0, "Range": 5000.0},
            ]
        )


class _FakePSA:
    def __init__(self, parameters: dict[str, Any], n_simulations: int, random_seed: int) -> None:
        self.n_simulations = n_simulations
        self.random_seed = random_seed

    def run(self) -> pd.DataFrame:
        rng = np.random.default_rng(self.random_seed)
        inc_cost = rng.normal(15000.0, 2000.0, size=self.n_simulations)
        inc_qaly = rng.normal(0.4, 0.05, size=self.n_simulations)
        return pd.DataFrame(
            {
                "incremental_cost": inc_cost,
                "incremental_qaly": inc_qaly,
                "ICER": inc_cost / inc_qaly,
            }
        )


class _FakeBIA:
    def __init__(self, base_results: dict[str, Any], params: dict[str, Any]) -> None:
        self.base_results = base_results
        self.params = params

    def calculate(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {"Year": 1, "Net_Budget_Impact": 1_200_000.0},
                {"Year": 2, "Net_Budget_Impact": 1_850_000.0},
                {"Year": 3, "Net_Budget_Impact": 2_400_000.0},
            ]
        )


@pytest.fixture
def patched_heor_pipeline(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Patch HEOR modules with fast deterministic stubs and isolate output directory."""
    monkeypatch.setattr(tools, "_load_cached_parameters", lambda *args, **kwargs: dict(SAMPLE_PARAMS))
    monkeypatch.setattr(tools, "run_complete_model", _fake_complete_model)
    monkeypatch.setattr(tools, "OneWaySensitivityAnalysis", _FakeOWSA)
    monkeypatch.setattr(tools, "ProbabilisticSensitivityAnalysis", _FakePSA)
    monkeypatch.setattr(tools, "BudgetImpactAnalysis", _FakeBIA)
    monkeypatch.setattr(tools, "DEFAULT_OUTPUTS_DIR", tmp_path)
    return tmp_path


# ---------------------------------------------------------------------------
# Unit tests (mocked pipeline)
# ---------------------------------------------------------------------------


def test_to_serializable_handles_numpy_and_pandas() -> None:
    payload = {
        "int_val": np.int64(7),
        "float_val": np.float64(3.14159265),
        "nan_val": float("nan"),
        "inf_val": float("inf"),
        "df": pd.DataFrame([{"a": 1, "b": 2.5}]),
    }
    clean = tools._to_serializable(payload)
    assert clean["int_val"] == 7
    assert isinstance(clean["int_val"], int)
    assert clean["float_val"] == 3.141593
    assert clean["nan_val"] == "nan"
    assert clean["inf_val"] == "inf"
    assert clean["df"] == [{"a": 1, "b": 2.5}]


def test_list_model_parameters(patched_heor_pipeline: Path) -> None:
    res = tools.list_model_parameters()
    assert res["status"] == "success"
    assert res["parameter_count"] == len(SAMPLE_PARAMS)
    assert res["parameters"]["drug_b_cost"] == 25000.0


def test_run_base_case_icer_and_wtp(patched_heor_pipeline: Path) -> None:
    # (25000 - 10000) / (4.4 - 4.0) = 37500.0
    res_50k = tools.run_base_case(wtp_threshold=50000.0)
    assert res_50k["status"] == "success"
    assert res_50k["icer"]["ICER"] == 37500.0
    assert res_50k["cost_effective_at_wtp"] is True

    res_30k = tools.run_base_case(wtp_threshold=30000.0)
    assert res_30k["cost_effective_at_wtp"] is False


def test_run_what_if_scenario_override_and_isolation(patched_heor_pipeline: Path) -> None:
    # Increasing Drug B cost to 35000 pushes ICER from 37500 -> 62500
    res = tools.run_what_if_scenario(
        param_name="drug_b_cost",
        new_value=35000.0,
        wtp_threshold=50000.0,
    )
    assert res["status"] == "success"
    assert res["modified_parameter"] == {
        "name": "drug_b_cost",
        "base_value": 25000.0,
        "new_value": 35000.0,
    }
    assert res["base_case_icer"] == 37500.0
    assert res["scenario_icer"] == 62500.0
    assert res["icer_change"] == 25000.0
    assert res["cost_effective_at_wtp"] is False

    # Confirm base parameters were NOT mutated by the what-if override
    base_after = tools.list_model_parameters()
    assert base_after["parameters"]["drug_b_cost"] == 25000.0


def test_run_what_if_scenario_unknown_parameter(patched_heor_pipeline: Path) -> None:
    res = tools.run_what_if_scenario(param_name="nonexistent_param", new_value=123.0)
    assert res["status"] == "error"
    assert "nonexistent_param" in res["error"]
    assert "drug_b_cost" in res["available_parameters"]


def test_run_one_way_sensitivity_ranks_top_drivers(patched_heor_pipeline: Path) -> None:
    res = tools.run_one_way_sensitivity(top_n=2)
    assert res["status"] == "success"
    assert res["total_parameters_tested"] == 3
    assert len(res["top_drivers"]) == 2
    assert res["top_drivers"][0]["Parameter"] == "drug_b_cost"


def test_run_probabilistic_sensitivity_summary(patched_heor_pipeline: Path) -> None:
    res = tools.run_probabilistic_sensitivity(n_simulations=250, wtp_threshold=50000.0, random_seed=42)
    assert res["status"] == "success"
    assert res["n_simulations"] == 250
    assert 0.0 <= res["prob_cost_effective_at_wtp"] <= 1.0
    assert res["icer_p05"] < res["median_icer"] < res["icer_p95"]


def test_export_hta_executive_summary_markdown(patched_heor_pipeline: Path) -> None:
    res = tools.export_hta_executive_summary(
        wtp_threshold=50000.0,
        include_psa=True,
        n_simulations=200,
        output_format="md",
        executive_narrative="Drug B is cost-effective at the $50,000/QALY threshold.",
    )
    assert res["status"] == "success"
    assert res["format"] == "md"

    exported_file = Path(res["file_path"])
    assert exported_file.exists()
    content = exported_file.read_text(encoding="utf-8")
    assert "# HTA Executive Summary: Drug A vs. Drug B" in content
    assert "Drug B is cost-effective at the $50,000/QALY threshold." in content
    assert "## 2. Base-Case Cost-Effectiveness Analysis" in content
    assert "## 3. Deterministic Sensitivity Analysis (Top OWSA Drivers)" in content
    assert "## 4. Probabilistic Sensitivity Analysis (PSA)" in content
    assert "## 5. Budget Impact Analysis (BIA)" in content


def test_export_hta_executive_summary_docx_fallback(
    patched_heor_pipeline: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(tools, "_write_docx_from_markdown", lambda *args, **kwargs: False)
    res = tools.export_hta_executive_summary(output_format="docx", include_psa=False)
    assert res["status"] == "success"
    assert res["format"] == "md"
    assert "python-docx" in res.get("note", "")
    assert Path(res["file_path"]).exists()


# ---------------------------------------------------------------------------
# Optional live integration tests (run against data/input/HEOR_Model.xlsx)
# ---------------------------------------------------------------------------


@pytest.mark.integration
@pytest.mark.skipif(
    not Path(tools.DEFAULT_MODEL_PATH).exists(),
    reason=f"{tools.DEFAULT_MODEL_PATH} not found in working directory.",
)
def test_live_excel_pipeline_and_hta_export(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tools, "DEFAULT_OUTPUTS_DIR", tmp_path)

    params_res = tools.list_model_parameters()
    assert params_res["status"] == "success"
    assert params_res["parameter_count"] > 0

    base_res = tools.run_base_case(wtp_threshold=50000.0)
    assert base_res["status"] == "success"
    assert "ICER" in base_res["icer"]

    export_res = tools.export_hta_executive_summary(
        wtp_threshold=50000.0,
        include_psa=False,
        output_format="md",
    )
    assert export_res["status"] == "success"
    assert Path(export_res["file_path"]).exists()