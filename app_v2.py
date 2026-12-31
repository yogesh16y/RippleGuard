
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
import itertools
from pathlib import Path

from ui import apply_theme, render_app_header, render_page_title, render_sidebar

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RippleGuard",
    page_icon="🌐",
    layout="wide"
)

apply_theme()

BASE_DIR = Path(__file__).resolve().parent

# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

try:
    components = pd.read_csv(
        BASE_DIR / "data" / "components_v2.csv"
    )

    dependencies = pd.read_csv(
        BASE_DIR / "data" / "dependencies_v2.csv"
    )

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# Check required columns
required_component_columns = {"component", "category"}
required_dependency_columns = {
    "source", "target", "dependency_group"
}

if not required_component_columns.issubset(components.columns):
    st.error("components_v2.csv is missing required columns.")
    st.stop()

if not required_dependency_columns.issubset(dependencies.columns):
    st.error("dependencies_v2.csv is missing required columns.")
    st.stop()

# --------------------------------------------------
# 3. CREATE NETWORK
# --------------------------------------------------

G = nx.DiGraph()

G.add_nodes_from(components["component"])

G.add_edges_from(
    dependencies[["source", "target"]].itertuples(
        index=False, name=None
    )
)

if not nx.is_directed_acyclic_graph(G):
    st.error("The dependency network contains a cycle.")
    st.stop()

# --------------------------------------------------
# 4. FAILURE SIMULATION FUNCTIONS
# --------------------------------------------------

# Original model: any failed dependency causes failure

def simulate_failure(G, initial_failures):

    invalid = set(initial_failures) - set(G.nodes())

    if invalid:
        raise ValueError(f"Unknown components: {invalid}")

    failed = set(initial_failures)
    queue = list(initial_failures)

    while queue:

        current = queue.pop(0)

        for component in G.successors(current):

            if component not in failed:
                failed.add(component)
                queue.append(component)

    return failed


# Backup-aware model: sources in the same group
# are alternative sources (OR logic).
# Different groups are separate requirements (AND logic).

def simulate_failure_v2(G, dependencies, initial_failures):

    invalid = set(initial_failures) - set(G.nodes())

    if invalid:
        raise ValueError(f"Unknown components: {invalid}")

    failed = set(initial_failures)
    changed = True

    while changed:

        changed = False

        for component in G.nodes():

            if component in failed:
                continue

            groups = dependencies[
                dependencies["target"] == component
            ].groupby("dependency_group")

            for group_name, group in groups:

                sources = group["source"].tolist()

                if all(source in failed for source in sources):

                    failed.add(component)
                    changed = True
                    break

    return failed


# --------------------------------------------------
# 5. INVESTMENT CONFIGURATION
# --------------------------------------------------

investments = {
    "Server UPS": 2,
    "Backup Network Switch": 3,
    "Backup Server": 4
}

BUDGET = 5

investment_dependencies = dependencies.copy()

# Server UPS is an alternative power source for Campus Server

investment_dependencies.loc[
    (investment_dependencies["source"] == "Main Power Distribution") &
    (investment_dependencies["target"] == "Campus Server"),
    "dependency_group"
] = "server_power"

# Additional investment dependencies

new_dependencies = pd.DataFrame({
    "source": [
        "Server UPS",
        "Backup Network Switch",
        "Backup Server"
    ],

    "target": [
        "Campus Server",
        "WiFi Network",
        "Student Portal"
    ],

    "dependency_group": [
        "server_power",
        "WiFi Network__Campus Network Switch",
        "Student Portal__Campus Server"
    ]
})

investment_dependencies = pd.concat(
    [investment_dependencies, new_dependencies],
    ignore_index=True
)


def simulate_investment(initial_failures, selected_investments):

    active_dependencies = investment_dependencies.copy()

    all_investments = set(investments.keys())
    selected = set(selected_investments)

    inactive = all_investments - selected

    # Remove backup sources that were not purchased

    active_dependencies = active_dependencies[
        ~active_dependencies["source"].isin(inactive)
    ]

    active_graph = G.copy()

    active_graph.add_nodes_from(selected)

    failed = simulate_failure_v2(
        active_graph,
        active_dependencies,
        initial_failures
    )

    return failed


# --------------------------------------------------
# 6. SIDEBAR NAVIGATION
# --------------------------------------------------

navigation_pages = [
    "Network Explorer",
    "Failure Simulator",
    "Redundancy Analysis",
    "Investment Optimisation",
    "Resilience Analysis",
]
component_categories = components.set_index("component")["category"].to_dict()
page = render_sidebar(
    navigation_pages,
    G.number_of_nodes(),
    G.number_of_edges(),
)
render_app_header()


# ==================================================
# MODULE 1: NETWORK EXPLORER
# ==================================================

if page == "Network Explorer":

    render_page_title(
        "Infrastructure Network Explorer",
        "Map the connections that keep campus services running.",
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Components", G.number_of_nodes())
    col2.metric("Dependencies", G.number_of_edges())
    col3.metric(
        "Network type",
        "DAG" if nx.is_directed_acyclic_graph(G) else "Cyclic",
    )

    show_labels = st.toggle(
        "Show component labels",
        value=True,
        key="network_show_labels",
    )

    with st.container(border=True):
        st.subheader("Campus dependency network")
        pos = nx.spring_layout(G, seed=42, k=1.2)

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
            line=dict(width=1, color="#CBD5E1"),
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

            node_colors.append(G.out_degree(node))

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text" if show_labels else "markers",
            text=node_text if show_labels else None,
            textposition="top center",
            hovertext=node_text,
            hoverinfo="text",
            marker=dict(
                size=18,
                color=node_colors,
                colorscale="Blues",
                showscale=True,
                colorbar=dict(title="Dependents"),
                line=dict(width=1, color="#FFFFFF")
            )
        )

        fig = go.Figure(data=[edge_trace, node_trace])

        fig.update_layout(
            height=620,
            showlegend=False,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#172033"),
            xaxis=dict(visible=False, showgrid=False, zeroline=False),
            yaxis=dict(visible=False, showgrid=False, zeroline=False)
        )

        st.plotly_chart(fig, width="stretch")

    with st.expander("Component information", expanded=True):
        selected_component = st.selectbox(
            "Select a component",
            list(G.nodes()),
            key="selected_component",
        )

        component_data = components[
            components["component"] == selected_component
        ]

        st.markdown(
            f"**Category:** {component_data.iloc[0]['category']}"
        )
        details_col1, details_col2 = st.columns(2)
        predecessors = list(G.predecessors(selected_component))
        successors = list(G.successors(selected_component))

        with details_col1:
            st.markdown("**Direct dependencies**")
            st.write(predecessors if predecessors else "None")
        with details_col2:
            st.markdown("**Direct dependents**")
            st.write(successors if successors else "None")
        st.metric(
            "Downstream dependents",
            len(nx.descendants(G, selected_component)),
        )


# ==================================================
# MODULE 2: FAILURE SIMULATOR
# ==================================================

elif page == "Failure Simulator":

    render_page_title(
        "Cascading Failure Simulator",
        "Select infrastructure components to simulate "
        "their failure and observe cascading effects.",
    )

    selected_failures = st.multiselect(
        "Select Failed Components",
        list(G.nodes()),
        key="basic_failures"
    )

    if st.button("Simulate Failure", type="primary"):

        if not selected_failures:

            st.warning("Please select at least one component.")

        else:

            with st.spinner("Tracing cascading failures..."):
                failed = simulate_failure(
                    G,
                    selected_failures
                )

            operational = set(G.nodes()) - failed

            total = G.number_of_nodes()

            disruption = len(failed) / total * 100

            col1, col2, col3 = st.columns(3)

            col1.metric("Failed Components", len(failed))

            col2.metric(
                "Operational Components",
                len(operational)
            )

            col3.metric(
                "Disruption",
                f"{disruption:.2f}%"
            )

            st.success("Failure scenario analyzed.")

            with st.container(border=True):
                st.subheader("Failed infrastructure")
                st.dataframe(
                    pd.DataFrame(
                        {
                            "Component": sorted(failed),
                            "Status": ["Failed"] * len(failed),
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )

            with st.expander("Operational infrastructure"):
                st.write(sorted(operational))

    st.caption(
        "This module uses the original single-source propagation "
        "model and does not account for backup alternatives."
    )


# ==================================================
# MODULE 3: REDUNDANCY ANALYSIS
# ==================================================

elif page == "Redundancy Analysis":

    render_page_title(
        "Redundancy Analysis",
        "Compare infrastructure failures with and without "
        "backup alternatives.",
    )

    selected_failures = st.multiselect(
        "Select Failed Components",
        list(G.nodes()),
        key="redundancy_failures"
    )

    if st.button("Analyse Redundancy", type="primary"):

        if not selected_failures:

            st.warning("Please select at least one component.")

        else:

            with st.spinner("Comparing redundancy scenarios..."):
                original_failed = simulate_failure(
                    G,
                    selected_failures
                )

                backup_failed = simulate_failure_v2(
                    G,
                    dependencies,
                    selected_failures
                )
            st.success("Redundancy comparison complete.")

            total = G.number_of_nodes()

            original_disruption = (
                len(original_failed) / total
            ) * 100

            backup_disruption = (
                len(backup_failed) / total
            ) * 100

            improvement = (
                original_disruption - backup_disruption
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Without Redundancy",
                f"{original_disruption:.2f}%"
            )

            col2.metric(
                "With Redundancy",
                f"{backup_disruption:.2f}%"
            )

            col3.metric(
                "Disruption Reduction",
                f"{improvement:.2f}%"
            )

            comparison = pd.DataFrame({
                "Model": [
                    "Without Redundancy",
                    "With Redundancy"
                ],

                "Failed Components": [
                    len(original_failed),
                    len(backup_failed)
                ],

                "Disruption (%)": [
                    round(original_disruption, 2),
                    round(backup_disruption, 2)
                ]
            })

            st.subheader("Failure Comparison")

            st.dataframe(
                comparison,
                width="stretch",
                hide_index=True,
            )

            st.subheader("Components Protected by Backups")

            protected = original_failed - backup_failed

            if protected:
                st.write(", ".join(sorted(protected)))

            else:

                st.info(
                    "No difference observed for this scenario."
                )


# ==================================================
# MODULE 4: INVESTMENT OPTIMISATION
# ==================================================

elif page == "Investment Optimisation":

    render_page_title(
        "Investment Optimisation",
        "Find the best combination of backup investments "
        "within the available budget.",
    )

    budget = st.number_input(
        "Available Budget (₹ lakh)",
        min_value=0,
        max_value=20,
        value=BUDGET
    )

    scenarios = {
        "Power Failure": [
            "Electricity Supply",
            "Backup Generator"
        ],

        "Network Switch Failure": [
            "Campus Network Switch"
        ],

        "Server Failure": [
            "Campus Server"
        ]
    }

    investment_names = list(investments.keys())

    results = []

    for r in range(len(investment_names) + 1):

        for combination in itertools.combinations(
            investment_names, r
        ):

            cost = sum(
                investments[name] for name in combination
            )

            if cost > budget:
                continue

            disruptions = []

            for scenario, failures in scenarios.items():

                failed = simulate_investment(
                    failures,
                    combination
                )

                failed_count = len(
                    set(failed) & set(G.nodes())
                )

                disruption = (
                    failed_count / G.number_of_nodes()
                ) * 100

                disruptions.append(disruption)

            average = sum(disruptions) / len(disruptions)

            results.append({
                "Investments": (
                    ", ".join(combination)
                    if combination else "None"
                ),

                "Cost (₹ lakh)": cost,

                "Average Disruption (%)": round(
                    average, 2
                ),

                "Resilience Score": round(
                    100 - average, 2
                )
            })

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by=[
            "Average Disruption (%)",
            "Cost (₹ lakh)"
        ]
    ).reset_index(drop=True)

    st.subheader("Investment combinations")

    st.dataframe(
        results_df,
        width="stretch",
        hide_index=True,
    )

    if not results_df.empty:

        best = results_df.iloc[0]

        st.divider()

        st.subheader("Recommended investment strategy")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Investment Cost",
            f"₹{best['Cost (₹ lakh)']} lakh"
        )

        col2.metric(
            "Average Disruption",
            f"{best['Average Disruption (%)']}%"
        )

        col3.metric(
            "Resilience Score",
            f"{best['Resilience Score']}%"
        )

        st.write("**Recommended Investments:**")
        st.write(best["Investments"])

        st.caption(
            "Costs are hypothetical. The model evaluates three "
            "investment options and three defined failure scenarios."
        )


# ==================================================
# MODULE 5: RESILIENCE ANALYSIS
# ==================================================

elif page == "Resilience Analysis":

    render_page_title(
        "Infrastructure Resilience Analysis",
        "Evaluate how investments affect the campus's "
        "ability to withstand infrastructure failures.",
    )

    scenarios = {
        "Power Failure": [
            "Electricity Supply",
            "Backup Generator"
        ],

        "Network Switch Failure": [
            "Campus Network Switch"
        ],

        "Server Failure": [
            "Campus Server"
        ]
    }

    selected_investments = st.multiselect(
        "Select Active Investments",
        list(investments.keys()),
        key="resilience_investments"
    )

    scenario_results = []

    for scenario, failures in scenarios.items():

        baseline_failed = simulate_investment(
            failures, []
        )

        improved_failed = simulate_investment(
            failures, selected_investments
        )

        total = G.number_of_nodes()

        baseline_disruption = (
            len(set(baseline_failed) & set(G.nodes())) / total
        ) * 100

        improved_disruption = (
            len(set(improved_failed) & set(G.nodes())) / total
        ) * 100

        scenario_results.append({

            "Scenario": scenario,

            "Without Investment (%)": round(
                baseline_disruption, 2
            ),

            "With Investment (%)": round(
                improved_disruption, 2
            ),

            "Resilience Score (%)": round(
                100 - improved_disruption, 2
            )
        })

    resilience_df = pd.DataFrame(scenario_results)

    st.subheader("Scenario-wise resilience")

    st.dataframe(
        resilience_df,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Disruption comparison")

    chart_data = resilience_df.melt(
        id_vars="Scenario",

        value_vars=[
            "Without Investment (%)",
            "With Investment (%)"
        ],

        var_name="Investment Status",
        value_name="Disruption (%)"
    )

    fig = px.bar(
        chart_data,
        x="Scenario",
        y="Disruption (%)",
        color="Investment Status",
        barmode="group",
        title="Disruption before and after investment",
        color_discrete_sequence=["#94A3B8", "#4263EB"],
    )
    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#172033"),
        legend_title_text="",
        margin=dict(l=24, r=36, t=48, b=48),
        height=420,
    )
    fig.update_traces(
        texttemplate="%{y:.1f}%",
        textposition="outside",
        cliponaxis=False,
    )
    fig.update_yaxes(
        range=[0, 115],
        dtick=20,
        ticksuffix="%",
        title=None,
        gridcolor="#E5EAF1",
        zeroline=False,
    )
    fig.update_xaxes(
        title=None,
        automargin=True,
        showgrid=False,
    )

    st.plotly_chart(
        fig,
        width="stretch",
    )

    average_resilience = resilience_df[
        "Resilience Score (%)"
    ].mean()

    average_improvement = (
        resilience_df["Without Investment (%)"].mean()
        - resilience_df["With Investment (%)"].mean()
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Average Resilience Score",
        f"{average_resilience:.2f}%"
    )

    col2.metric(
        "Average Disruption Reduction",
        f"{average_improvement:.2f}%"
    )

    st.caption(
        "Results are hypothetical simulations based on the "
        "defined dependency network, investment assumptions "
        "and selected failure scenarios. The resilience score "
        "is a custom indicator, not a standard reliability metric."
    )

