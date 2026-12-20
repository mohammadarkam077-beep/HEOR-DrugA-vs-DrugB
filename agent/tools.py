"""Tool wrappers exposing the HEOR-DrugA-vs-DrugB pipeline to the Gemini AI agent.

Place this file at: agent/tools.py
(Create an empty agent/__init__.py file alongside it.)
"""

from __future__ import annotations

import copy
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from analysis.budget_impact import BudgetImpactAnalysis
from analysis.model_runner import run_complete_model
from analysis.one_way_sa import OneWaySensitivityAnalysis
from analysis.psa import ProbabilisticSensitivityAnalysis
from models.parameter_loader import ParameterLoader
from utils.excel_reader import ExcelReader

DEFAULT_MODEL_PATH = "data/input/HEOR_Model.xlsx"
DEFAULT_PARAMS_SHEET = "Parameters"
DEFAULT_OUTPUTS_DIR = Path("data/outputs")
DEFAULT_PSA_CSV = DEFAULT_OUTPUTS_DIR / "psa_results.csv"


def _to_serializable(obj: Any) -> Any:
    """Recursively convert NumPy/Pandas/custom objects into JSON-safe Python types."""
    if obj is None or isinstance(obj, (str, int, float, bool)):
        if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
            return str(obj)
        return obj
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        val = float(obj)
        return str(val) if (np.isnan(val) or np.isinf(val)) else round(val, 6)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return [_to_serializable(v) for v in obj.tolist()]
    if isinstance(obj, pd.DataFrame):
        return [_to_serializable(row) for row in obj.to_dict(orient="records")]
    if isinstance(obj, pd.Series):
        return _to_serializable(obj.to_dict())
    if isinstance(obj, dict):
        return {str(k): _to_serializable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_to_serializable(v) for v in obj]
    if hasattr(obj, "__dict__"):
        return _to_serializable(vars(obj))
    return str(obj)


@lru_cache(maxsize=2)
def _load_cached_parameters(
    filepath: str = DEFAULT_MODEL_PATH,
    sheet_name: str = DEFAULT_PARAMS_SHEET,
) -> Any:
    """Load and validate base-case parameters from HEOR_Model.xlsx once per session."""
    reader = ExcelReader(filepath)
    raw_params = reader.read_sheet(sheet_name)
    loader = ParameterLoader(raw_params)
    if hasattr(loader, "validate"):
        return loader.validate()
    return loader.load() if hasattr(loader, "load") else loader


def get_base_parameters(
    filepath: str = DEFAULT_MODEL_PATH,
    sheet_name: str = DEFAULT_PARAMS_SHEET,
) -> Any:
    """Return a fresh deep copy of base-case parameters so mutations never leak."""
    return copy.deepcopy(_load_cached_parameters(filepath, sheet_name))


def _extract_param_dict(params: Any) -> dict[str, Any]:
    """Normalize dict or object-style parameter containers to a plain dict."""
    if isinstance(params, dict):
        return params
    if hasattr(params, "to_dict"):
        return params.to_dict()
    if hasattr(params, "__dict__"):
        return vars(params)
    raise TypeError(f"Unsupported parameters container type: {type(params).__name__}")


def _set_param_value(params: Any, param_name: str, new_value: float) -> Any:
    """Update a single parameter in either a dict or attribute-based container."""
    if isinstance(params, dict):
        if param_name not in params:
            raise KeyError(param_name)
        params[param_name] = new_value
        return params
    if hasattr(params, param_name):
        setattr(params, param_name, new_value)
        return params
    raise KeyError(param_name)


def _call_complete_model(params: Any, wtp_threshold: float) -> dict[str, Any]:
    """Call run_complete_model with willingness_to_pay if supported."""
    try:
        return run_complete_model(params, willingness_to_pay=wtp_threshold)
    except TypeError:
        return run_complete_model(params)


def list_model_parameters() -> dict[str, Any]:
    """List all available HEOR model parameter names and their base-case values.

    Call this tool before running a what-if scenario if you are unsure of the exact
    parameter key name in HEOR_Model.xlsx.
    """
    try:
        params = get_base_parameters()
        param_dict = _extract_param_dict(params)
        return {
            "status": "success",
            "parameter_count": len(param_dict),
            "parameters": _to_serializable(param_dict),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def run_base_case(wtp_threshold: float = 30000.0) -> dict[str, Any]:
    """Run the base-case Cost-Effectiveness Analysis (CEA) for Drug A vs Drug B.

    Args:
        wtp_threshold: Willingness-to-pay threshold in currency per QALY (default 30000.0).

    Returns:
        Dictionary with Drug A outcomes, Drug B outcomes, ICER metrics, and
        cost-effectiveness status at the specified WTP threshold.
    """
    try:
        params = get_base_parameters()
        results = _call_complete_model(params, wtp_threshold)
        icer_block = results.get("icer", {})
        icer_val = icer_block.get("ICER") if isinstance(icer_block, dict) else None

        is_cost_effective = None
        if isinstance(icer_val, (int, float, np.number)) and np.isfinite(float(icer_val)):
            is_cost_effective = float(icer_val) <= float(wtp_threshold)

        return {
            "status": "success",
            "wtp_threshold": wtp_threshold,
            "cost_effective_at_wtp": is_cost_effective,
            "drug_a": _to_serializable(results.get("drug_a")),
            "drug_b": _to_serializable(results.get("drug_b")),
            "icer": _to_serializable(icer_block),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def run_what_if_scenario(
    param_name: str,
    new_value: float,
    wtp_threshold: float = 30000.0,
) -> dict[str, Any]:
    """Run a deterministic what-if scenario by overriding one model parameter.

    Args:
        param_name: Exact parameter name from list_model_parameters().
        new_value: New numeric value to test for that parameter.
        wtp_threshold: Willingness-to-pay threshold per QALY (default 30000.0).

    Returns:
        Dictionary comparing base-case ICER against the modified scenario results.
    """
    try:
        base_params = get_base_parameters()
        available_keys = list(_extract_param_dict(base_params).keys())

        scenario_params = copy.deepcopy(base_params)
        try:
            old_value = _extract_param_dict(base_params)[param_name]
            _set_param_value(scenario_params, param_name, new_value)
        except KeyError:
            return {
                "status": "error",
                "error": f"Unknown parameter '{param_name}'.",
                "available_parameters": available_keys,
            }

        base_results = _call_complete_model(base_params, wtp_threshold)
        scenario_results = _call_complete_model(scenario_params, wtp_threshold)

        base_icer = base_results.get("icer", {}).get("ICER")
        scenario_icer = scenario_results.get("icer", {}).get("ICER")

        icer_change = None
        if (
            isinstance(base_icer, (int, float, np.number))
            and isinstance(scenario_icer, (int, float, np.number))
            and np.isfinite(float(base_icer))
            and np.isfinite(float(scenario_icer))
        ):
            icer_change = round(float(scenario_icer) - float(base_icer), 2)

        is_cost_effective = None
        if isinstance(scenario_icer, (int, float, np.number)) and np.isfinite(float(scenario_icer)):
            is_cost_effective = float(scenario_icer) <= float(wtp_threshold)

        return {
            "status": "success",
            "modified_parameter": {
                "name": param_name,
                "base_value": _to_serializable(old_value),
                "new_value": new_value,
            },
            "wtp_threshold": wtp_threshold,
            "base_case_icer": _to_serializable(base_icer),
            "scenario_icer": _to_serializable(scenario_icer),
            "icer_change": icer_change,
            "cost_effective_at_wtp": is_cost_effective,
            "scenario_drug_a": _to_serializable(scenario_results.get("drug_a")),
            "scenario_drug_b": _to_serializable(scenario_results.get("drug_b")),
            "scenario_icer_details": _to_serializable(scenario_results.get("icer")),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def run_one_way_sensitivity(
    top_n: int = 5,
    export_csv: bool = False,
) -> dict[str, Any]:
    """Run One-Way Sensitivity Analysis (OWSA) and return the top ICER drivers.

    Args:
        top_n: Number of top-ranked parameters to return (default 5, max 20).
        export_csv: Whether to also export results to CSV via OneWaySensitivityAnalysis.

    Returns:
        Dictionary with the top influential parameters and their low/high ICER impact.
    """
    try:
        top_n = max(1, min(int(top_n), 20))
        params = get_base_parameters()
        owsa = OneWaySensitivityAnalysis(params)
        owsa_results = owsa.run()

        if export_csv and hasattr(owsa, "export_csv"):
            owsa.export_csv(owsa_results)

        if isinstance(owsa_results, pd.DataFrame):
            df = owsa_results.copy()
            for candidate_col in ("Range", "ICER_Range", "Spread", "ICER_Spread", "Impact"):
                if candidate_col in df.columns:
                    df = df.sort_values(by=candidate_col, ascending=False)
                    break
            return {
                "status": "success",
                "total_parameters_tested": len(df),
                "columns": list(df.columns),
                "top_drivers": _to_serializable(df.head(top_n)),
            }

        return {
            "status": "success",
            "results": _to_serializable(owsa_results),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def run_probabilistic_sensitivity(
    n_simulations: int = 1000,
    wtp_threshold: float = 30000.0,
    random_seed: int = 42,
) -> dict[str, Any]:
    """Run Probabilistic Sensitivity Analysis (PSA) via Monte Carlo simulation.

    Args:
        n_simulations: Number of Monte Carlo iterations (clamped between 100 and 5000).
        wtp_threshold: Willingness-to-pay threshold per QALY (default 30000.0).
        random_seed: Random seed for reproducibility (default 42).

    Returns:
        Dictionary summarizing PSA outcomes and probability of cost-effectiveness at WTP.
    """
    try:
        n_sims = max(100, min(int(n_simulations), 5000))
        params = get_base_parameters()
        try:
            psa = ProbabilisticSensitivityAnalysis(
                parameters=params,
                n_simulations=n_sims,
                random_seed=int(random_seed),
            )
        except TypeError:
            psa = ProbabilisticSensitivityAnalysis(
                parameters=params,
                n_simulations=n_sims,
            )
        psa_output = psa.run()

        df = psa_output if isinstance(psa_output, pd.DataFrame) else None
        if df is None and DEFAULT_PSA_CSV.exists():
            df = pd.read_csv(DEFAULT_PSA_CSV)

        summary: dict[str, Any] = {
            "status": "success",
            "n_simulations": n_sims,
            "random_seed": random_seed,
            "wtp_threshold": wtp_threshold,
        }

        if df is not None and not df.empty:
            summary["columns"] = list(df.columns)
            inc_cost_col = next(
                (
                    c
                    for c in df.columns
                    if c.lower() in ("incremental cost", "inc_cost", "incremental_cost", "delta_cost")
                ),
                None,
            )
            inc_qaly_col = next(
                (
                    c
                    for c in df.columns
                    if c.lower() in ("incremental qalys", "incremental qaly", "inc_qaly", "incremental_qaly", "delta_qaly", "inc_qalys")
                ),
                None,
            )
            if inc_cost_col and inc_qaly_col:
                nmb = df[inc_qaly_col] * wtp_threshold - df[inc_cost_col]
                summary["prob_cost_effective_at_wtp"] = round(float((nmb > 0).mean()), 4)
                summary["mean_incremental_cost"] = round(float(df[inc_cost_col].mean()), 2)
                summary["mean_incremental_qaly"] = round(float(df[inc_qaly_col].mean()), 4)

            icer_col = next((c for c in df.columns if c.lower() == "icer"), None)
            if icer_col:
                finite_icers = df[icer_col].replace([np.inf, -np.inf], np.nan).dropna()
                if not finite_icers.empty:
                    summary["median_icer"] = round(float(finite_icers.median()), 2)
                    summary["icer_p05"] = round(float(finite_icers.quantile(0.05)), 2)
                    summary["icer_p95"] = round(float(finite_icers.quantile(0.95)), 2)
        else:
            summary["raw_output"] = _to_serializable(psa_output)

        return summary
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def run_budget_impact_analysis(population_growth: float = 0.02) -> dict[str, Any]:
    """Run the Budget Impact Analysis (BIA) for Drug A vs Drug B.

    Args:
        population_growth: Annual eligible population growth rate as a decimal (default 0.02 for 2%).

    Returns:
        Dictionary containing the calculated multi-year budget impact table/metrics.
    """
    try:
        params = get_base_parameters()
        base_results = _call_complete_model(params, 30000.0)
        try:
            bia = BudgetImpactAnalysis(base_results, params, population_growth=population_growth)
        except TypeError:
            bia = BudgetImpactAnalysis(base_results, params)
        bia_results = bia.calculate()
        return {
            "status": "success",
            "population_growth": population_growth,
            "budget_impact": _to_serializable(bia_results),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def _format_kv_markdown(data: Any) -> list[str]:
    """Render a dict or list of dicts as clean Markdown bullets or a pipe table."""
    if isinstance(data, dict) and data:
        return [f"- **{k}**: {v}" for k, v in data.items()]
    if isinstance(data, list) and data and isinstance(data[0], dict):
        cols = list(data[0].keys())
        lines = [
            "| " + " | ".join(str(c) for c in cols) + " |",
            "| " + " | ".join("---" for _ in cols) + " |",
        ]
        for row in data[:10]:
            lines.append("| " + " | ".join(str(row.get(c, "")) for c in cols) + " |")
        return lines
    return [str(data)]


def _build_hta_markdown(
    wtp_threshold: float,
    base_case: dict[str, Any],
    owsa: dict[str, Any],
    psa: dict[str, Any] | None,
    bia: dict[str, Any],
    executive_narrative: str,
) -> str:
    """Assemble a payer/HTA-ready Markdown executive summary from verified outputs."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    icer_block = base_case.get("icer", {})
    icer_val = icer_block.get("ICER") if isinstance(icer_block, dict) else "N/A"
    ce_flag = base_case.get("cost_effective_at_wtp")
    ce_text = (
        "Cost-effective"
        if ce_flag is True
        else ("Not cost-effective" if ce_flag is False else "Undetermined")
    )

    narrative = executive_narrative.strip() or (
        f"At a willingness-to-pay (WTP) threshold of ${wtp_threshold:,.0f}/QALY, "
        f"the Drug A vs. Drug B evaluation yields a base-case ICER of {icer_val} ({ce_text})."
    )

    lines = [
        "# HTA Executive Summary: Drug A vs. Drug B",
        f"*Generated: {timestamp} | WTP Threshold: ${wtp_threshold:,.0f}/QALY*",
        "",
        "## 1. Executive Decision Summary",
        narrative,
        "",
        "## 2. Base-Case Cost-Effectiveness Analysis",
        "### Drug A",
        *_format_kv_markdown(base_case.get("drug_a", {})),
        "",
        "### Drug B",
        *_format_kv_markdown(base_case.get("drug_b", {})),
        "",
        "### Incremental Results",
        *_format_kv_markdown(icer_block),
        "",
        "## 3. Deterministic Sensitivity Analysis (Top OWSA Drivers)",
        *_format_kv_markdown(owsa.get("top_drivers", owsa.get("results", []))),
        "",
    ]

    if psa is not None:
        psa_clean = {k: v for k, v in psa.items() if k not in ("status", "columns")}
        lines.extend([
            "## 4. Probabilistic Sensitivity Analysis (PSA)",
            *_format_kv_markdown(psa_clean),
            "",
        ])

    lines.extend([
        "## 5. Budget Impact Analysis (BIA)",
        *_format_kv_markdown(bia.get("budget_impact", {})),
        "",
    ])
    return "\n".join(lines)


def _write_docx_from_markdown(md_text: str, output_path: Path) -> bool:
    """Convert the structured HTA summary Markdown into a clean .docx file if python-docx is installed."""
    try:
        from docx import Document  # type: ignore[import-not-found]
    except ImportError:
        return False

    doc = Document()
    for raw_line in md_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# "):
            doc.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:].replace("**", ""), style="List Bullet")
        else:
            doc.add_paragraph(line.replace("*", ""))

    doc.save(str(output_path))
    return True


def export_hta_executive_summary(
    wtp_threshold: float = 30000.0,
    include_psa: bool = True,
    n_simulations: int = 1000,
    output_format: str = "md",
    executive_narrative: str = "",
) -> dict[str, Any]:
    """Generate and export an HTA Executive Summary report to data/outputs/.

    Runs base-case CEA, top-5 OWSA, optional PSA, and BIA, then writes a
    payer-ready summary file that Streamlit automatically surfaces for download.

    Args:
        wtp_threshold: Willingness-to-pay threshold per QALY (default 30000.0).
        include_psa: Whether to include Monte Carlo PSA results (default True).
        n_simulations: PSA iterations if include_psa is True (default 1000).
        output_format: 'md' for Markdown (default) or 'docx' for Word (falls back to 'md' if python-docx is missing).
        executive_narrative: Optional short HTA interpretation written by the agent.

    Returns:
        Dictionary with the exported file path, format, and a short preview.
    """
    try:
        DEFAULT_OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

        base_case = run_base_case(wtp_threshold=wtp_threshold)
        if base_case.get("status") != "success":
            return {"status": "error", "error": f"Base-case failed: {base_case.get('error')}"}

        owsa = run_one_way_sensitivity(top_n=5, export_csv=False)
        psa = (
            run_probabilistic_sensitivity(n_simulations=n_simulations, wtp_threshold=wtp_threshold)
            if include_psa
            else None
        )
        bia = run_budget_impact_analysis()

        md_text = _build_hta_markdown(
            wtp_threshold=wtp_threshold,
            base_case=base_case,
            owsa=owsa,
            psa=psa,
            bia=bia,
            executive_narrative=executive_narrative,
        )

        fmt = output_format.strip().lower().lstrip(".")
        note = ""
        if fmt == "docx":
            out_path = DEFAULT_OUTPUTS_DIR / "hta_executive_summary.docx"
            if not _write_docx_from_markdown(md_text, out_path):
                out_path = DEFAULT_OUTPUTS_DIR / "hta_executive_summary.md"
                out_path.write_text(md_text, encoding="utf-8")
                fmt = "md"
                note = "python-docx is not installed; exported as Markdown (.md) instead."
        else:
            fmt = "md"
            out_path = DEFAULT_OUTPUTS_DIR / "hta_executive_summary.md"
            out_path.write_text(md_text, encoding="utf-8")

        result: dict[str, Any] = {
            "status": "success",
            "file_path": str(out_path),
            "format": fmt,
            "wtp_threshold": wtp_threshold,
            "summary_preview": md_text[:1200],
        }
        if note:
            result["note"] = note
        return result
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


HEOR_TOOLS = [
    list_model_parameters,
    run_base_case,
    run_what_if_scenario,
    run_one_way_sensitivity,
    run_probabilistic_sensitivity,
    run_budget_impact_analysis,
    export_hta_executive_summary,
]
