"""Streamlit AI Copilot tab with live chart updates and HTA report downloads for HEOR-DrugA-vs-DrugB.

Place this file at: visualization/agent_chat.py

Integration into visualization/dashboard.py (2 lines):
    from visualization.agent_chat import render_agent_chat
    # Inside one of your st.tabs([...]) or main layout:
    render_agent_chat()

You can also test it standalone from the repo root:
    streamlit run visualization/agent_chat.py
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from agent.heor_agent import DEFAULT_MODEL, HEORAgent
from agent.tools import export_hta_executive_summary

OUTPUTS_DIR = Path("data/outputs")
PSA_CSV = OUTPUTS_DIR / "psa_results.csv"
BIA_CSV = OUTPUTS_DIR / "budget_impact.csv"

MIME_BY_SUFFIX = {
    ".md": "text/markdown",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".pdf": "application/pdf",
    ".csv": "text/csv",
}

QUICK_PROMPTS = [
    ("Base-Case ICER", "Run the base-case analysis and summarize Drug A vs Drug B at $50,000 and $100,000/QALY."),
    ("Top OWSA Drivers", "Run one-way sensitivity analysis and explain the top 5 ICER drivers."),
    ("Run PSA (1,000 sims)", "Run probabilistic sensitivity analysis with 1,000 simulations at a $50,000/QALY WTP threshold."),
    ("Budget Impact", "Run the budget impact analysis and summarize the payer takeaways."),
    ("Export HTA Brief", "Generate and export an HTA executive summary report at $50,000/QALY."),
]


def _snapshot_output_mtimes(directory: Path = OUTPUTS_DIR) -> dict[str, float]:
    """Record modification timestamps for output files before an agent turn."""
    if not directory.exists():
        return {}
    return {
        str(path): path.stat().st_mtime
        for path in directory.iterdir()
        if path.is_file()
    }


def _find_updated_files(
    before: dict[str, float],
    directory: Path = OUTPUTS_DIR,
) -> list[Path]:
    """Return output files created or modified during the latest agent turn."""
    if not directory.exists():
        return []
    updated: list[Path] = []
    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        prev_mtime = before.get(str(path))
        if prev_mtime is None or path.stat().st_mtime > prev_mtime:
            updated.append(path)
    return updated


def _render_psa_charts(csv_path: Path, wtp_threshold: float) -> None:
    """Render interactive CE Plane and CEAC charts from psa_results.csv."""
    df = pd.read_csv(csv_path)
    if df.empty:
        return

    inc_cost_col = next(
        (c for c in df.columns if c.lower() in ("inc_cost", "incremental_cost", "delta_cost")),
        None,
    )
    inc_qaly_col = next(
        (c for c in df.columns if c.lower() in ("inc_qaly", "incremental_qaly", "delta_qaly", "inc_qalys")),
        None,
    )
    if not (inc_cost_col and inc_qaly_col):
        st.dataframe(df.head(15), use_container_width=True)
        return

    col1, col2 = st.columns(2)
    with col1:
        fig_ce = px.scatter(
            df,
            x=inc_qaly_col,
            y=inc_cost_col,
            title="Cost-Effectiveness Plane (PSA)",
            labels={inc_qaly_col: "Incremental QALYs", inc_cost_col: "Incremental Cost"},
            opacity=0.55,
        )
        fig_ce.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_ce.add_vline(x=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_ce, use_container_width=True)

    with col2:
        wtp_grid = [i * 10000 for i in range(0, 21)]
        probs = [
            float(((df[inc_qaly_col] * w - df[inc_cost_col]) >= 0).mean())
            for w in wtp_grid
        ]
        ceac_df = pd.DataFrame({"WTP ($/QALY)": wtp_grid, "Prob. Cost-Effective": probs})
        fig_ceac = px.line(
            ceac_df,
            x="WTP ($/QALY)",
            y="Prob. Cost-Effective",
            title="Cost-Effectiveness Acceptability Curve (CEAC)",
            markers=True,
        )
        fig_ceac.add_vline(
            x=wtp_threshold,
            line_dash="dot",
            annotation_text=f"WTP ${wtp_threshold:,.0f}",
        )
        fig_ceac.update_yaxes(range=[0, 1.05], tickformat=".0%")
        st.plotly_chart(fig_ceac, use_container_width=True)


def _render_bia_chart(csv_path: Path) -> None:
    """Render an interactive bar chart from budget_impact.csv."""
    df = pd.read_csv(csv_path)
    if df.empty:
        return

    x_col = df.columns[0]
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    y_col = next(
        (c for c in numeric_cols if "impact" in c.lower() or "budget" in c.lower() or "net" in c.lower()),
        numeric_cols[-1] if numeric_cols else None,
    )
    if y_col:
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            title="Budget Impact Analysis",
            text_auto=".2s",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.dataframe(df, use_container_width=True)


def _render_downloadable_report(file_path: Path, key_prefix: str) -> None:
    """Render a preview (for Markdown) and download button for an exported HTA report."""
    suffix = file_path.suffix.lower()
    mime = MIME_BY_SUFFIX.get(suffix, "application/octet-stream")
    file_bytes = file_path.read_bytes()

    st.download_button(
        label=f"Download {file_path.name}",
        data=file_bytes,
        file_name=file_path.name,
        mime=mime,
        key=f"dl_{key_prefix}_{file_path.name}",
    )
    if suffix == ".md":
        st.markdown(file_bytes.decode("utf-8", errors="replace"))


def _render_live_visuals(
    updated_files: list[Path],
    wtp_threshold: float,
    key_prefix: str = "live",
) -> None:
    """Display charts, tables, or downloadable HTA summaries refreshed by the latest turn."""
    if not updated_files:
        return

    with st.expander("Live Updated Charts & Exported Reports", expanded=True):
        for file_path in updated_files:
            suffix = file_path.suffix.lower()
            name = file_path.name.lower()
            try:
                if suffix in {".md", ".docx", ".pdf"}:
                    _render_downloadable_report(file_path, key_prefix=key_prefix)
                elif suffix in {".png", ".jpg", ".jpeg", ".webp"}:
                    st.image(str(file_path), caption=file_path.name, use_container_width=True)
                elif name == "psa_results.csv":
                    _render_psa_charts(file_path, wtp_threshold)
                elif name == "budget_impact.csv":
                    _render_bia_chart(file_path)
                elif suffix == ".csv":
                    st.caption(f"Updated table: `{file_path.name}`")
                    st.dataframe(pd.read_csv(file_path).head(20), use_container_width=True)
            except Exception as exc:
                st.warning(f"Could not render `{file_path.name}`: {exc}")


def _get_or_init_agent(api_key: str | None, model_name: str) -> HEORAgent | None:
    """Lazily initialize and cache HEORAgent inside st.session_state."""
    needs_init = (
        "heor_agent" not in st.session_state
        or st.session_state.get("heor_agent_model") != model_name
        or (api_key and st.session_state.get("heor_agent_key") != api_key)
    )
    if needs_init:
        try:
            st.session_state.heor_agent = HEORAgent(model=model_name, api_key=api_key or None)
            st.session_state.heor_agent_model = model_name
            st.session_state.heor_agent_key = api_key or ""
        except ValueError as exc:
            st.info(str(exc))
            return None
    return st.session_state.heor_agent


def _render_hta_export_bar(wtp_threshold: float) -> None:
    """One-click HTA executive summary generator and download bar."""
    with st.expander("One-Click HTA Executive Summary Export", expanded=False):
        exp_col1, exp_col2, exp_col3 = st.columns([1.5, 1.5, 2])
        with exp_col1:
            export_fmt = st.selectbox("Format", options=["md", "docx"], index=0)
        with exp_col2:
            include_psa = st.checkbox("Include PSA (1,000 sims)", value=True)
        with exp_col3:
            st.write("")
            if st.button("Generate HTA Summary Now", use_container_width=True):
                with st.spinner("Building HTA executive summary..."):
                    res = export_hta_executive_summary(
                        wtp_threshold=wtp_threshold,
                        include_psa=include_psa,
                        output_format=export_fmt,
                    )
                if res.get("status") == "success":
                    st.session_state.latest_hta_report = res["file_path"]
                    if res.get("note"):
                        st.info(res["note"])
                else:
                    st.error(f"Export failed: {res.get('error')}")

        latest_path = st.session_state.get("latest_hta_report")
        if latest_path and Path(latest_path).exists():
            _render_downloadable_report(Path(latest_path), key_prefix="toolbar")


def render_agent_chat() -> None:
    """Render the HEOR AI Copilot chat tab with live chart updates and report downloads."""
    st.subheader("HEOR AI Copilot (Drug A vs Drug B)")
    st.caption(
        "Ask questions, run what-if scenarios, export HTA briefs, or trigger OWSA, PSA, and BIA directly against your Python model."
    )

    # Controls bar
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 1])
    with ctrl_col1:
        wtp_threshold = st.number_input(
            "Default WTP Threshold ($/QALY)",
            min_value=10000.0,
            max_value=500000.0,
            value=50000.0,
            step=10000.0,
        )
    with ctrl_col2:
        model_name = st.text_input("Gemini Model", value=DEFAULT_MODEL)
    with ctrl_col3:
        st.write("")
        if st.button("Reset Chat", use_container_width=True):
            if "heor_agent" in st.session_state:
                st.session_state.heor_agent.reset()
            st.session_state.chat_messages = []
            st.rerun()

    _render_hta_export_bar(wtp_threshold=wtp_threshold)

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        api_key = st.text_input(
            "Gemini API Key (or set GEMINI_API_KEY in .env)",
            type="password",
        )

    agent = _get_or_init_agent(api_key=api_key, model_name=model_name)
    if agent is None:
        return

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Quick-action prompt buttons
    btn_cols = st.columns(len(QUICK_PROMPTS))
    queued_prompt: str | None = None
    for idx, (label, prompt_text) in enumerate(QUICK_PROMPTS):
        if btn_cols[idx].button(label, use_container_width=True):
            queued_prompt = prompt_text

    # Render prior chat turns
    for turn_idx, msg in enumerate(st.session_state.chat_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("updated_files"):
                _render_live_visuals(
                    [Path(p) for p in msg["updated_files"] if Path(p).exists()],
                    wtp_threshold=wtp_threshold,
                    key_prefix=f"turn_{turn_idx}",
                )

    # Chat input
    user_input = st.chat_input("Ask about ICER, what-if pricing, OWSA drivers, PSA, BIA, or HTA exports...")
    prompt = queued_prompt or user_input

    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            before_snapshot = _snapshot_output_mtimes()
            with st.spinner("Running HEOR model & analyzing results..."):
                reply = agent.ask(prompt)
            updated_files = _find_updated_files(before_snapshot)

            st.markdown(reply)
            _render_live_visuals(
                updated_files,
                wtp_threshold=wtp_threshold,
                key_prefix=f"turn_{len(st.session_state.chat_messages)}",
            )

        st.session_state.chat_messages.append(
            {
                "role": "assistant",
                "content": reply,
                "updated_files": [str(p) for p in updated_files],
            }
        )


if __name__ == "__main__":
    st.set_page_config(page_title="HEOR AI Copilot", layout="wide")
    render_agent_chat()