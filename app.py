
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import numpy as np
from collections import deque
from pathlib import Path

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="RippleGuard",
    page_icon="🌐",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"

st.title("🌐 RippleGuard")
st.caption(
    "Graph-Based Cascading Failure Simulation "
    "and Infrastructure Resilience Analysis"
)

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

def create_network_plot(G, failed=None):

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
        mode="markers+text",
        text=node_text,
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
        xaxis=dict(visible=False),
        yaxis=dict(visible=False)
    )

    return fig


# --------------------------------
# 6. SIDEBAR NAVIGATION
# --------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Network Explorer",
        "Failure Simulator",
        "Risk Analysis",
        "Resilience Analysis"
    ]
)

st.sidebar.divider()

st.sidebar.write(
    f"Total Components: {G.number_of_nodes()}"
)

st.sidebar.write(
    f"Total Dependencies: {G.number_of_edges()}"
)


# --------------------------------
# 7. NETWORK EXPLORER
# --------------------------------

if page == "Network Explorer":

    st.header("Network Explorer")

    st.write(
        "Explore the dependency relationships "
        "between campus infrastructure components."
    )

    selected = st.selectbox(
        "Select a component",
        list(G.nodes())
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

    st.subheader("Campus Dependency Network")

    st.plotly_chart(
        create_network_plot(G),
        use_container_width=True
    )

    st.subheader("Selected Component Details")

    st.write(
        "Depends on:",
        list(G.predecessors(selected))
    )

    st.write(
        "Directly supports:",
        list(G.successors(selected))
    )


# --------------------------------
# 8. FAILURE SIMULATOR
# --------------------------------

elif page == "Failure Simulator":

    st.header("Failure Simulator")

    st.write(
        "Select a component to simulate its failure "
        "and observe cascading effects."
    )

    selected = st.selectbox(
        "Select initial failure",
        list(G.nodes())
    )

    if st.button("Run Failure Simulation"):

        failed = simulate_failure(G, selected)

        total = G.number_of_nodes()
        failed_count = len(failed)
        operational = total - failed_count

        disruption = (
            failed_count / total
        ) * 100

        st.session_state["last_failed"] = failed
        st.session_state["last_initial"] = selected

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Failed Components",
            failed_count
        )

        col2.metric(
            "Operational Components",
            operational
        )

        col3.metric(
            "Disruption",
            f"{disruption:.2f}%"
        )

    if "last_failed" in st.session_state:

        st.subheader("Failure Propagation Network")

        st.plotly_chart(
            create_network_plot(
                G,
                st.session_state["last_failed"]
            ),
            use_container_width=True
        )

        failed = st.session_state["last_failed"]

        st.subheader("Affected Components")

        st.dataframe(
            pd.DataFrame({
                "Component": list(failed),
                "Status": ["Failed"] * len(failed)
            }),
            use_container_width=True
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

    st.header("Risk Analysis")

    st.write(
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

    risk_df["criticality_score"] = (
        0.35 * nx.out_degree_centrality(G).values().__iter__().__next__()
        if False else 0
    )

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

    st.subheader("Structural Criticality Ranking")

    st.dataframe(
        risk_df.round(4),
        use_container_width=True
    )

    st.subheader("Top 10 Critical Components")

    top = risk_df.head(10).sort_values(
        "criticality_score"
    )

    st.bar_chart(
        top.set_index("component")[
            "criticality_score"
        ]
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
            use_container_width=True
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

    st.header("Resilience Analysis")

    st.write(
        "Compare how different failure scenarios "
        "affect campus infrastructure."
    )

    impact_file = RESULTS_DIR / "component_impact.csv"

    if impact_file.exists():

        impact_df = pd.read_csv(impact_file)

        st.subheader("Component Failure Impact")

        st.dataframe(
            impact_df,
            use_container_width=True
        )

        top = impact_df.nlargest(
            10,
            "disruption_percentage"
        )

        st.subheader("Most Disruptive Components")

        st.bar_chart(
            top.set_index("component")[
                "disruption_percentage"
            ]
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
            use_container_width=True
        )

        st.bar_chart(
            comparison_df.set_index("strategy")[
                "average_disruption"
            ]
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
