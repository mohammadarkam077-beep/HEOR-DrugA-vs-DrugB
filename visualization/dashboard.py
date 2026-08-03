import sys
from pathlib import Path
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

# Add project root to Python path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

import streamlit as st
from utils.excel_reader import ExcelReader
from models.parameter_loader import ParameterLoader
from analysis.model_runner import run_complete_model
import analysis.model_runner as mr
import inspect

st.write("Imported from:", inspect.getfile(mr))
st.write("Signature:", inspect.signature(mr.run_complete_model))
st.write("Local Signature:", inspect.signature(run_complete_model))
from analysis.one_way_sa import OneWaySensitivityAnalysis
from analysis.budget_impact import BudgetImpactAnalysis
from analysis.psa import ProbabilisticSensitivityAnalysis
from visualization.budget_impact_plot import BudgetImpactPlot
from visualization.tornado_plot import TornadoPlot
from zipfile import ZipFile
from pathlib import Path

from pathlib import Path

def file_exists(filepath):
    return Path(filepath).exists()


def safe_download_button(label, filepath, download_name, mime="application/octet-stream"):
    if file_exists(filepath):
        with open(filepath, "rb") as file:
            st.download_button(
                label=label,
                data=file,
                file_name=download_name,
                mime=mime,
                use_container_width=True,
            )
    else:
        st.warning(f"⚠️ {download_name} not available.")

st.set_page_config(
    page_title="HEOR Dashboard",
    layout="wide"
)

# ======================================================
# SIDEBAR
# ======================================================

with st.sidebar:

    st.title("📊 HEOR Dashboard")

    st.markdown(
        """
        **Drug A vs Drug B**

        Health Economic Evaluation Dashboard
        """
    )

    st.divider()

    st.subheader("👤 Developer")

    st.markdown(
        """
    **Mohammad Arkam**

    M.Pharm (Industrial Pharmacy)

    Delhi Pharmaceutical Sciences and Research University (DPSRU)
    """
    )

    st.divider()

    st.subheader("📌 Analysis Included")

    st.success("✅ Cost-Effectiveness Analysis")

    st.success("✅ Probabilistic Sensitivity Analysis")

    st.success("✅ Tornado Analysis")

    st.success("✅ Budget Impact Analysis")

    st.divider()

    st.subheader("⚙️ Model Settings")

    st.metric(
        "Time Horizon",
        "5 Years"
    )

    st.metric(
        "Cycle Length",
        "1 Month"
    )

    st.metric(
        "Discount Rate",
        "3%"
    )

    st.metric(
        "WTP Threshold",
        "$30,000/QALY"
    )

    st.divider()

    st.subheader("⚙️ Interactive Settings")

    wtp_threshold = st.slider(
        "WTP Threshold ($/QALY)",
        min_value=10000,
        max_value=100000,
        value=30000,
        step=5000,
    )

    population_growth = st.slider(
        "Population Growth (%)",
        min_value=0,
        max_value=10,
        value=2,
        step=1,
    )

    population_growth = population_growth / 100

    st.caption("Version 1.0")

    st.caption("Developed using Python & Streamlit")

    st.caption("© 2026 Mohammad Arkam")

st.title("HEOR Drug A vs Drug B")

st.markdown("---")

st.header("Executive Summary")

st.markdown("")

# -----------------------------------
# Load Model Results
# -----------------------------------

excel = ExcelReader("data/input/HEOR_Model.xlsx")

df = excel.read_sheet("Parameters")

loader = ParameterLoader(df)

parameters = loader.validate()

import inspect

st.write(inspect.getfile(run_complete_model))
st.code(str(inspect.signature(run_complete_model)))

results = run_complete_model(parameters,
                             willingness_to_pay=wtp_threshold,
                             )

# -----------------------------------
# Executive KPIs
# -----------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Drug A Cost 💊",
        f"${results['drug_a']['Total Cost']:,.2f}"
    )

with col2:
    st.metric(
        "Drug B Cost 💊",
        f"${results['drug_b']['Total Cost']:,.2f}"
    )

with col3:
    st.metric(
        "💰 ICER",
        f"${results['icer']['ICER']:,.2f}"
    )

decision = (
    "Cost-effective"
    if results["icer"]["ICER"] < wtp_threshold
    else "Not Cost-effective"
)

with col4:
    st.metric(
        "📋 Decision",
        decision
    )

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📊 Results",
        "📈 Cost-Effectiveness",
        "💰 Budget Impact",
        "📥 Downloads"
    ]
)

with tab1:

    st.subheader("Treatment Outcomes")

    comparison_df = pd.DataFrame({
        "Metric": [
            "Total Cost",
            "Total QALYs",
            "Life Years"
        ],
        "Drug A": [
            results["drug_a"]["Total Cost"],
            results["drug_a"]["Total QALYs"],
            results["drug_a"]["Life Years"]
        ],
        "Drug B": [
            results["drug_b"]["Total Cost"],
            results["drug_b"]["Total QALYs"],
            results["drug_b"]["Life Years"]
        ]
    })

    st.dataframe(
        comparison_df,
        hide_index=True,
        use_container_width=True
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:

        cost_df = pd.DataFrame({
            "Treatment": ["Drug A", "Drug B"],
            "Cost": [
                results["drug_a"]["Total Cost"],
                results["drug_b"]["Total Cost"]
            ]
        })

        fig_cost = px.bar(
            cost_df,
            x="Treatment",
            y="Cost",
            color="Treatment",
            text_auto=".2f",
            title="Total Cost Comparison"
        )

        fig_cost.update_layout(
            showlegend=False,
            xaxis_title="Treatment",
            yaxis_title="Total Cost ($)"
        )

        st.plotly_chart(
            fig_cost,
            use_container_width=True
        )

    with col2:

        qaly_df = pd.DataFrame({
            "Treatment": ["Drug A", "Drug B"],
            "QALYs": [
                results["drug_a"]["Total QALYs"],
                results["drug_b"]["Total QALYs"]
            ]
        })

        fig_qaly = px.bar(
            qaly_df,
            x="Treatment",
            y="QALYs",
            color="Treatment",
            text_auto=".3f",
            title="QALY Comparison"
        )

        fig_qaly.update_layout(
            showlegend=False,
            xaxis_title="Treatment",
            yaxis_title="QALYs"
        )

        st.plotly_chart(
            fig_qaly,
            use_container_width=True
        )

    st.markdown("---")

    ly_df = pd.DataFrame({
        "Treatment": ["Drug A", "Drug B"],
        "Life Years": [
            results["drug_a"]["Life Years"],
            results["drug_b"]["Life Years"]
        ]
    })

    fig_ly = px.bar(
        ly_df,
        x="Treatment",
        y="Life Years",
        color="Treatment",
        text_auto=".3f",
        title="Life Years Comparison"
    )

    fig_ly.update_layout(
        showlegend=False,
        xaxis_title="Treatment",
        yaxis_title="Life Years"
    )

    st.plotly_chart(
        fig_ly,
        use_container_width=True
    )

with tab2:

    st.header("Cost-Effectiveness Analysis")

    st.markdown("---")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Incremental Cost",
            f"${results['icer']['Incremental Cost']:,.2f}"
        )

    with c2:
        st.metric(
            "Incremental QALYs",
            f"{results['icer']['Incremental QALYs']:.3f}"
        )

    with c3:
        st.metric(
            "ICER",
            f"${results['icer']['ICER']:,.2f}"
        )

    st.markdown("---")

    icer_df = pd.DataFrame({
        "Outcome": ["Drug A", "Drug B"],
        "Cost": [
            results["drug_a"]["Total Cost"],
            results["drug_b"]["Total Cost"]
        ],
        "QALYs": [
            results["drug_a"]["Total QALYs"],
            results["drug_b"]["Total QALYs"]
        ]
    })

    fig_ce = px.scatter(
        icer_df,
        x="QALYs",
        y="Cost",
        color="Outcome",
        size=[25,25],
        text="Outcome",
        title="Cost-Effectiveness Comparison"
    )

    fig_ce.update_traces(
        textposition="top center"
    )

    fig_ce.update_layout(
        xaxis_title="QALYs",
        yaxis_title="Cost ($)"
    )

    st.plotly_chart(
        fig_ce,
        use_container_width=True
    )

    st.markdown("---")

    threshold = wtp_threshold

    if results["icer"]["ICER"] < threshold:

        st.success(
            f"""
            Drug A is COST-EFFECTIVE.

            ICER = ${results['icer']['ICER']:,.2f}

            Threshold = ${threshold:,.0f}
            """
        )

    else:

        st.error(
            f"""
            Drug A is NOT COST-EFFECTIVE.

            ICER = ${results['icer']['ICER']:,.2f}

            Threshold = ${threshold:,.0f}
            """
        )

    st.markdown("### Incremental Results")

    incremental_df = pd.DataFrame({

        "Parameter":[
            "Incremental Cost",
            "Incremental QALYs",
            "ICER"
        ],

        "Value":[

            results["icer"]["Incremental Cost"],

            results["icer"]["Incremental QALYs"],

            results["icer"]["ICER"]

        ]

    })

    st.markdown("---")

    st.subheader("Probabilistic Cost-Effectiveness Plane")

    from pathlib import Path

    psa_file = Path("data/outputs/psa_results.csv")

    if psa_file.exists():
        psa_df = pd.read_csv(psa_file)
    else:
        st.info("Running Probabilistic Sensitivity Analysis...")

        psa = ProbabilisticSensitivityAnalysis(
            parameters=parameters,
            n_simulations=1000
        )

        psa_df = psa.run()

    fig_plane = px.scatter(

        psa_df,

        x="Incremental QALYs",

        y="Incremental Cost",

        title="Probabilistic Cost-Effectiveness Plane (1,000 PSA Simulations)",

        opacity=0.45,

        color_discrete_sequence=["royalblue"]

    )

    # -----------------------------
    # WTP Threshold Line
    # -----------------------------

    wtp = wtp_threshold

    x_max = 1.0

    fig_plane.add_shape(
        type="line",
        x0=0,
        y0=0,
        x1=x_max,
        y1=wtp * x_max,
        line=dict(
            color="red",
            width=3,
            dash="dash"
        )
    )

    fig_plane.add_annotation(
        x=0.55,
        y=(wtp_threshold * 0.55) + 8000,
        text=f"WTP Threshold (${wtp_threshold:,}/QALY)",
        showarrow=False,
        font=dict(
            color="red",
            size=13
        ),
        bgcolor="black"
    )

    fig_plane.update_traces(

        marker=dict(

            size=6,

            line=dict(
                width=0.3,
                color="black"
            )

        )

    )

    fig_plane.add_vline(

        x=0,

        line_dash="dash",

        line_color="black"

    )

    fig_plane.add_hline(

        y=0,

        line_dash="dash",

        line_color="black"

    )

    fig_plane.update_layout(

        height=750,

        showlegend=False,

        xaxis_title="Incremental QALYs",

        yaxis_title="Incremental Cost ($)",

        title_x=0.35

    )

    # ---------------------------------------
    # Mean PSA Result
    # ---------------------------------------

    mean_qaly = psa_df["Incremental QALYs"].mean()

    mean_cost = psa_df["Incremental Cost"].mean()

    fig_plane.add_scatter(

        x=[mean_qaly],

        y=[mean_cost],

        mode="markers+text",

        text=["Mean"],

        textposition="top center",

        marker=dict(

            color="red",

            size=16,

            symbol="diamond"

        ),

        name="Mean PSA"

    )

    fig_plane.update_xaxes(

        range=[-0.2, 1.0],

        zeroline=True,

        zerolinecolor="black",

        zerolinewidth=2

    )

    fig_plane.update_yaxes(

        range=[-100000, 300000],

        zeroline=True,

        zerolinecolor="black",

        zerolinewidth=2,

        tickformat=".0%"
    )

    st.plotly_chart(

        fig_plane,

        use_container_width=True,

        key="ce_plane"

    )

    import os

    os.makedirs("data/outputs", exist_ok=True)

    try:
        fig_plane.write_image(
            "data/outputs/ce_plane.png"
        )
    except Exception:
        pass

    st.markdown("---")

    st.subheader(
        "Cost-Effectiveness Acceptability Curve"
    )

    wtp_range = np.arange(
        0,
        300001,
        5000
    )

    probabilities = []

    for wtp in wtp_range:
            nmb = (

                wtp *

                psa_df["Incremental QALYs"]

                -

                psa_df["Incremental Cost"]

            )

            probability = (

                nmb > 0

            ).mean()

            probabilities.append(
                probability
            )

    ceac_df = pd.DataFrame(

        {

            "WTP": wtp_range,

            "Probability": probabilities

        }
    )

    fig_ceac = px.line(

        ceac_df,

        x="WTP",

        y="Probability",

        title="Cost-Effectiveness Acceptability Curve"
    )

    fig_ceac.add_vline(

        x=wtp_threshold,

        line_dash="dash",

        line_color="red",

        annotation_text= f"WTP Threshold (${wtp_threshold:,}/QALY)",

        annotation_position="top"
    )

    fig_ceac.update_traces(

        mode="lines+markers",

        marker=dict(
            size=7
        ),

        line=dict(
            width=5,
            color="lime"
        )
    )

    fig_ceac.update_layout(

        template="plotly_dark",

        xaxis_title="WTP Threshold ($/QALY)",

        yaxis_title="Probability Cost-Effective",

        yaxis=dict(
            range=[0,1]
        )
    )

    st.plotly_chart(

        fig_ceac,

        use_container_width=True,

        key="ceac"

    )

    try:
        fig_ceac.write_image(
            "data/outputs/ceac.png"
        )
    except Exception:
        pass

    prob_30k = (
        psa_df["Incremental Cost"]
        <
        wtp_threshold * psa_df["Incremental QALYs"]
    ).mean()

    probability = ceac_df.loc[
        ceac_df["WTP"] == wtp_threshold,
        "Probability"
    ].iloc[0]

    st.success(
        f"""
    ### At a willingness-to-pay threshold of ${wtp_threshold:,}/QALY

    Probability Drug A is cost-effective

    # {probability:.1%}
    """
    )

    fig_ceac.update_layout(

        template="plotly_dark",

        height=750,

        title_x=0.25,

        xaxis_title="Willingness-to-Pay Threshold ($/QALY)",

        yaxis_title="Probability Cost-Effective",

        yaxis=dict(
            range=[0, 1],
            tickformat=".0%"
        ),

        hovermode="x unified"
    )    

    st.info("""

    ### How to Interpret the CEAC

    🟢 **North-East (NE)**  
    Higher Cost • Higher Effectiveness

    🟢 **South-East (SE)**  
    Lower Cost • Higher Effectiveness (**Dominant**)

    🟢 **North-West (NW)**  
    Higher Cost • Lower Effectiveness (**Dominated**)

    🟢 **South-West (SW)**  
    Lower Cost • Lower Effectiveness

    """)

    st.markdown("---")

    st.subheader("One-Way Sensitivity Analysis")

    owsa = OneWaySensitivityAnalysis(parameters)

    tornado_df = owsa.run()
    owsa.export_csv(tornado_df)

    tornado = TornadoPlot(
        tornado_df,
        results["icer"]["ICER"]
    )

    fig = tornado.plot(save=True)

    st.pyplot(fig)

    st.dataframe(
        incremental_df,
        hide_index=True,
        use_container_width=True
    )

with tab3:

    st.subheader("Budget Impact Analysis")

    bia = BudgetImpactAnalysis(

        results,

        parameters,

        population_growth=population_growth,

    )

    budget_df = bia.calculate()

    budget_plot = BudgetImpactPlot(
        "data/outputs/budget_impact.csv"
    )

    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "Eligible Population",
            f"{parameters['cohort_size']:,}"
        )

    with c2:

        st.metric(
            "Budget Per Patient",
            f"${results['drug_a']['Total Cost']:,.0f}"
        )

    with c3:

        st.metric(
            "5-Year Budget Impact",
            f"${budget_df['Cumulative Budget Impact'].iloc[-1]:,.0f}"
        )

    with c4:

        st.metric(
            "Population Growth",
            f"{bia.population_growth*100:.1f}%"
        )

    left, right = st.columns(2)

    with left:

        fig = budget_plot.annual_budget_plot(
            save=True
        )

        st.pyplot(fig)

    with right:

        fig = budget_plot.cumulative_budget_plot(
            save=True
        )

        st.pyplot(fig)

    left, right = st.columns(2)

    with left:

        fig = budget_plot.treated_population_plot(
            save=True
        )

        st.pyplot(fig)

    with right:

        fig = budget_plot.combined_budget_plot(
            save=True
        )

    st.pyplot(fig)

    st.markdown("---")

    st.subheader("Budget Impact Results")

    st.dataframe(

        budget_df,

        hide_index=True,

        use_container_width=True

    )

    csv = budget_df.to_csv(index=False)

    st.download_button(

        "Download Budget Impact Results",

        csv,

        file_name="budget_impact.csv",

        mime="text/csv"

    )

with tab4:

    st.subheader("Downloads")

    st.markdown("---")

    st.header("📊 Model Outputs")

    csv = comparison_df.to_csv(index=False).encode()

    st.download_button(

        "Download Results CSV",

        csv,

        file_name="results.csv",

        use_container_width=True,

        mime="text/csv"
    )

    st.caption("Complete cost-effectiveness results")

    safe_download_button(
        "Download PSA Results",
        "data/outputs/psa_results.csv",
        "psa_results.csv",
        "text/csv",
    )

    safe_download_button(
        "Download OWSA Results",
        "data/outputs/owsa_results.csv",
        "owsa_results.csv",
        "text/csv",
    )

    safe_download_button(
        "Download Budget Impact",
        "data/outputs/budget_impact.csv",
        "budget_impact.csv",
        "text/csv",
    )

    st.markdown("---")

    st.header("📈 Figures")

    html = fig_plane.to_html()

    st.download_button(
        "Download CE Plane (Interactive HTML)",
        html,
        file_name="ce_plane.html",
        mime="text/html"
    )

    html = fig_ceac.to_html()

    st.download_button(
        "Download CEAC (Interactive HTML)",
        html,
        file_name="ceac.html",
        mime="text/html"
    )

    safe_download_button(
        "Download Tornado Diagram",
        "data/outputs/tornado_plot.png",
        "tornado_plot.png",
        "image/png",
    )

    safe_download_button(
        "Download Budget Impact Plot",
        "data/outputs/budget_impact.png",
        "budget_impact.png",
        "image/png",
    )

    safe_download_button(
        "Download Complete Project",
        "data/outputs/HEOR_Results.zip",
        "HEOR_Results.zip",
        "application/zip",
    )

    st.markdown("---")

    st.success(
    """
    Download the complete HEOR project.

    Includes:

    • Results CSV

    • PSA

    • OWSA

    • Budget Impact

    • All figures

    • ZIP archive
    """
    )

    zip_path = "data/outputs/HEOR_Results.zip"

    with ZipFile(zip_path,"w") as zip_file:

        for file in Path("data/outputs").glob("*"):

            if file.name == "HEOR_Results.zip":
                continue

            zip_file.write(
                file,
                arcname=file.name
            )

    with open(zip_path,"rb") as file:

        st.download_button(

            "Download Complete Project",

            file,

            file_name="HEOR_Results.zip"
        )