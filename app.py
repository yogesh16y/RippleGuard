
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import numpy as np
from collections import deque
from pathlib import Path

from ui import apply_theme, render_app_header, render_page_title, render_sidebar

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="RippleGuard",
    page_icon="🌐",
    layout="wide"
)

apply_theme()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"

# --------------------------------
# 2. LOAD DATA
# --------------------------------

@st.cache_data
def load_data():
    components = pd.read_csv(
        DATA_DIR / "components.csv"
    )

    dependencies = pd.read_csv(
        DATA_DIR / "dependencies.csv"
    )

    return components, dependencies


try:
    components_df, dependencies_df = load_data()
except FileNotFoundError:
    st.error(
        "Dataset files not found. "
        "Check the data folder."
    )
    st.stop()


# --------------------------------
# 3. BUILD NETWORK
# --------------------------------

G = nx.DiGraph()

G.add_nodes_from(components_df["component"])

G.add_edges_from(
    dependencies_df[
        ["source", "target"]
    ].itertuples(index=False, name=None)
)


# --------------------------------
# 4. FAILURE PROPAGATION
# --------------------------------

def simulate_failure(G, initial_failure):

    if initial_failure not in G:
        raise ValueError("Component not found")

    failed = {initial_failure}
    queue = deque([initial_failure])

    while queue:

        current = queue.popleft()

        for component in G.successors(current):

            if component not in failed:

                failed.add(component)
                queue.append(component)

    return failed


# --------------------------------
# 5. NETWORK VISUALIZATION
# --------------------------------

def create_network_plot(G, failed=None, show_labels=True):

    if failed is None:
        failed = set()

    pos = nx.spring_layout(
        G,
        seed=42,
        k=1.5
    )

    edge_x = []
    edge_y = []

    for source, target in G.edges():

        x0, y0 = pos[source]
        x1, y1 = pos[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=1, color="#94A3B8"),
        hoverinfo="none"
    )

    node_x = []
    node_y = []
    node_text = []
    node_colors = []

    for node in G.nodes():

        x, y = pos[node]

        node_x.append(x)
        node_y.append(y)
        node_text.append(node)

        if node in failed:
            node_colors.append("#EF4444")
        else:
            node_colors.append("#22C55E")

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text" if show_labels else "markers",
        text=node_text if show_labels else None,
        textposition="top center",
        hovertext=node_text,
        hoverinfo="text",
        marker=dict(
            size=17,
            color=node_colors,
            line=dict(width=1, color="white")
        )
    )

    fig = go.Figure(
        data=[edge_trace, node_trace]
    )

    # Add arrows to show dependency direction
    for source, target in G.edges():

        x0, y0 = pos[source]
        x1, y1 = pos[target]

        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1,
            arrowwidth=1,
            arrowcolor="#64748B"
        )

    fig.update_layout(
        height=650,
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#172033"),
        xaxis=dict(visible=False, showgrid=False, zeroline=False),
        yaxis=dict(visible=False, showgrid=False, zeroline=False)
    )

    return fig


def create_ranked_bar_chart(data, category, value, color, value_suffix="", decimals=1):
    chart_data = data[[category, value]].copy()
    chart_data[value] = pd.to_numeric(chart_data[value], errors="coerce")
    chart_data = chart_data.dropna(subset=[value]).sort_values(value, ascending=True)
    labels = chart_data[category].astype(str).tolist()
    values = chart_data[value].tolist()
    label_margin = min(280, max(170, max((len(label) for label in labels), default=0) * 7))
    upper_bound = max(values, default=0) * 1.15
    if value_suffix == "%":
        upper_bound = max(100, upper_bound)
    else:
        upper_bound = max(upper_bound, 0.01)

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=color,
            text=[f"{value:.{decimals}f}{value_suffix}" for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                f"<b>%{{y}}</b><br>{value}: %{{x:.{decimals}f}}"
                f"{value_suffix}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        height=max(340, 46 * len(labels) + 60),
        margin=dict(l=label_margin, r=70, t=16, b=48),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#172033", size=13),
        showlegend=False,
        bargap=0.32,
        xaxis=dict(
            range=[0, upper_bound],
            title=None,
            ticksuffix=value_suffix,
            gridcolor="#E5EAF1",
            zeroline=False,
            showline=False,
        ),
        yaxis=dict(
            title=None,
            categoryorder="array",
            categoryarray=labels,
            automargin=True,
            showgrid=False,
            showline=False,
        ),
    )
    return fig


# --------------------------------
# 6. SIDEBAR NAVIGATION
# --------------------------------

navigation_pages = [
    "Network Explorer",
    "Failure Simulator",
    "Risk Analysis",
    "Resilience Analysis",
]
component_categories = (
    components_df.set_index("component")["category"].to_dict()
    if "category" in components_df.columns
    else {}
)
page = render_sidebar(
    navigation_pages,
    G.number_of_nodes(),
    G.number_of_edges(),
)
render_app_header()


# --------------------------------
# 7. NETWORK EXPLORER
# --------------------------------

if page == "Network Explorer":

    render_page_title(
        "Network Explorer",
        "Explore the dependency relationships "
        "between campus infrastructure components."
    )

    selected = st.selectbox(
        "Select a component",
        list(G.nodes()),
        key="selected_component",
    )

    show_labels = st.toggle(
        "Show component labels",
        value=True,
        key="network_show_labels",
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Direct Dependencies",
        G.in_degree(selected)
    )

    col2.metric(
        "Direct Dependents",
        G.out_degree(selected)
    )

    col3.metric(
        "Downstream Components",
        len(nx.descendants(G, selected))
    )

    with st.container(border=True):
        st.subheader("Campus Dependency Network")
        st.plotly_chart(
            create_network_plot(G, show_labels=show_labels),
            width="stretch",
        )

    with st.expander("Selected component details", expanded=True):
        st.markdown(f"**Category:** {component_categories.get(selected, 'Infrastructure')}")
        details_col1, details_col2 = st.columns(2)
        with details_col1:
            st.markdown("**Depends on**")
            predecessors = list(G.predecessors(selected))
            st.write(predecessors if predecessors else "No direct dependencies.")
        with details_col2:
            st.markdown("**Directly supports**")
            successors = list(G.successors(selected))
            st.write(successors if successors else "No direct dependents.")


# --------------------------------
# 8. FAILURE SIMULATOR
# --------------------------------

elif page == "Failure Simulator":

    render_page_title(
        "Failure Simulator",
        "Select a component to simulate its failure "
        "and observe cascading effects."
    )

    selected = st.selectbox(
        "Select initial failure",
        list(G.nodes())
    )

    if st.button("Run Failure Simulation", type="primary"):
        with st.spinner("Tracing cascading failures..."):
            failed = simulate_failure(G, selected)
            st.session_state["last_failed"] = failed
            st.session_state["last_initial"] = selected
        st.success("Failure scenario analyzed.")

    if "last_failed" in st.session_state:
        failed = st.session_state["last_failed"]
        total = G.number_of_nodes()
        failed_count = len(failed)
        operational = total - failed_count
        disruption = failed_count / total * 100

        col1, col2, col3 = st.columns(3)
        col1.metric("Failed Components", failed_count)
        col2.metric("Operational Components", operational)
        col3.metric("Disruption", f"{disruption:.2f}%")

        with st.container(border=True):
            st.subheader(
                f"Failure propagation from {st.session_state['last_initial']}"
            )
            st.plotly_chart(
                create_network_plot(
                    G,
                    failed,
                    show_labels=st.session_state.get("network_show_labels", True),
                ),
                width="stretch",
            )

        st.subheader("Affected components")
        st.dataframe(
            pd.DataFrame({
                "Component": sorted(failed),
                "Status": ["Failed"] * len(failed)
            }),
            width="stretch",
            hide_index=True,
        )

        unaffected = [
            node for node in G.nodes()
            if node not in failed
        ]

        with st.expander("View operational components"):
            st.write(unaffected)


# --------------------------------
# 9. RISK ANALYSIS
# --------------------------------

elif page == "Risk Analysis":

    render_page_title(
        "Risk Analysis",
        "Analyse structural importance and "
        "simulated component unavailability."
    )

    out_degree = dict(G.out_degree())

    betweenness = nx.betweenness_centrality(G)

    risk_df = pd.DataFrame({
        "component": list(G.nodes()),
        "out_degree": [
            out_degree[node] for node in G.nodes()
        ],
        "betweenness": [
            betweenness[node] for node in G.nodes()
        ],
        "downstream_count": [
            len(nx.descendants(G, node))
            for node in G.nodes()
        ]
    })

    risk_df["out_centrality"] = (
        risk_df["out_degree"] / (G.number_of_nodes() - 1)
    )

    risk_df["criticality_score"] = (
        0.35 * risk_df["out_centrality"] +
        0.25 * risk_df["betweenness"] +
        0.40 * (
            risk_df["downstream_count"] /
            (G.number_of_nodes() - 1)
        )
    )

    risk_df = risk_df.sort_values(
        "criticality_score",
        ascending=False
    )

    with st.container(border=True):
        st.subheader("Structural criticality ranking")
        st.dataframe(
            risk_df.round(4),
            width="stretch",
            hide_index=True,
        )

    st.subheader("Top 10 critical components")
    top = risk_df.head(10).sort_values("criticality_score")
    st.plotly_chart(
        create_ranked_bar_chart(
            top,
            "component",
            "criticality_score",
            "#4263EB",
            decimals=4,
        ),
        width="stretch",
    )

    risk_file = (
        RESULTS_DIR / "component_risk_analysis.csv"
    )

    if risk_file.exists():

        monte_carlo_risk = pd.read_csv(risk_file)

        st.subheader(
            "Monte Carlo Unavailability Results"
        )

        st.dataframe(
            monte_carlo_risk.head(10),
            width="stretch",
            hide_index=True,
        )

    else:

        st.info(
            "Run the Day 4 Monte Carlo notebook "
            "to display simulated unavailability results."
        )


# --------------------------------
# 10. RESILIENCE ANALYSIS
# --------------------------------

elif page == "Resilience Analysis":

    render_page_title(
        "Resilience Analysis",
        "Compare how different failure scenarios "
        "affect campus infrastructure."
    )

    impact_file = RESULTS_DIR / "component_impact.csv"

    if impact_file.exists():

        impact_df = pd.read_csv(impact_file)

        st.subheader("Component failure impact")

        st.dataframe(
            impact_df,
            width="stretch",
            hide_index=True,
        )

        top = impact_df.nlargest(
            10,
            "disruption_percentage"
        )

        st.subheader("Most Disruptive Components")

        st.plotly_chart(
            create_ranked_bar_chart(
                top,
                "component",
                "disruption_percentage",
                "#14B8A6",
                value_suffix="%",
            ),
            width="stretch",
        )

    else:

        st.warning(
            "Run the Day 5 experiment notebook "
            "to generate component_impact.csv."
        )

    comparison_file = (
        RESULTS_DIR / "strategy_comparison.csv"
    )

    if comparison_file.exists():

        comparison_df = pd.read_csv(
            comparison_file
        )

        st.subheader("Strategy Comparison")

        st.dataframe(
            comparison_df,
            width="stretch",
            hide_index=True,
        )

        st.plotly_chart(
            create_ranked_bar_chart(
                comparison_df,
                "strategy",
                "average_disruption",
                "#4263EB",
                value_suffix="%",
            ),
            width="stretch",
        )

    else:

        st.info(
            "Strategy comparison data is not available yet."
        )


# --------------------------------
# 11. FOOTER
# --------------------------------

st.divider()

st.caption(
    "RippleGuard | Experimental infrastructure "
    "resilience modelling prototype"
)

st.caption(
    "Results are based on a hypothetical campus "
    "network and stated simulation assumptions."
)
