import streamlit as st


THEME_CSS = """
<style>
:root {
  color-scheme: light;
  --rg-bg: #f7f9fc;
  --rg-surface: #ffffff;
  --rg-text: #172033;
  --rg-muted: #64748b;
  --rg-border: #e5eaf1;
  --rg-primary: #4263eb;
  --rg-teal: #14b8a6;
  --rg-radius: 18px;
  --rg-shadow: 0 8px 24px rgba(23, 32, 51, 0.045);
  --rg-transition: 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.stApp,
[data-testid="stAppViewContainer"] {
  background: var(--rg-bg);
  color: var(--rg-text);
}

[data-testid="stHeader"] {
  background: rgba(247, 249, 252, 0.9);
}

[data-testid="stAppViewContainer"] .main .block-container {
  max-width: 1480px;
  padding: 1.6rem 2.4rem 4rem;
}

[data-testid="stSidebar"] {
  background: var(--rg-surface);
  border-right: 1px solid var(--rg-border);
}

[data-testid="stSidebar"] .block-container {
  padding-top: 1.4rem;
}

.rg-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.25rem 0 1.5rem;
}

.rg-brand-mark {
  display: grid;
  width: 2.5rem;
  height: 2.5rem;
  place-items: center;
  border-radius: 13px;
  background: linear-gradient(140deg, #4263eb, #14b8a6);
  color: white;
  font-size: 0.84rem;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.rg-brand-name {
  color: var(--rg-text);
  font-size: 1.02rem;
  font-weight: 750;
  line-height: 1.2;
}

.rg-brand-caption,
.rg-eyebrow,
.rg-topbar-label {
  color: var(--rg-muted);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.rg-brand-caption {
  margin-top: 0.2rem;
  font-size: 0.59rem;
}

.rg-topbar-label {
  letter-spacing: 0.08em;
}

.rg-page-heading {
  margin: 0.5rem 0 1.6rem;
}

.rg-page-heading h1 {
  margin: 0.2rem 0 0.35rem;
  color: var(--rg-text);
  font-size: clamp(1.8rem, 3vw, 2.4rem);
  font-weight: 750;
  letter-spacing: -0.045em;
}

.rg-page-heading p {
  max-width: 780px;
  margin: 0;
  color: var(--rg-muted);
  font-size: 1rem;
  line-height: 1.65;
}

.rg-eyebrow {
  margin: 0;
  color: var(--rg-primary);
}

[data-testid="stMetric"] {
  min-height: 7rem;
  padding: 1.05rem 1.15rem;
  border: 1px solid var(--rg-border);
  border-radius: var(--rg-radius);
  background: var(--rg-surface);
  box-shadow: var(--rg-shadow);
  transition: box-shadow var(--rg-transition), transform var(--rg-transition);
}

[data-testid="stMetric"]:hover {
  box-shadow: 0 12px 28px rgba(23, 32, 51, 0.08);
  transform: translateY(-1px);
}

[data-testid="stMetricLabel"] {
  color: var(--rg-muted);
}

[data-testid="stMetricValue"] {
  color: var(--rg-text);
  font-weight: 730;
}

[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: var(--rg-border);
  border-radius: var(--rg-radius);
  background: var(--rg-surface);
  box-shadow: var(--rg-shadow);
}

[data-testid="stDataFrame"],
[data-testid="stPlotlyChart"] {
  border: 1px solid var(--rg-border);
  border-radius: 14px;
  background: var(--rg-surface);
  overflow: hidden;
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  border-color: var(--rg-border);
  border-radius: 12px;
  background: var(--rg-surface);
  transition: border-color var(--rg-transition), box-shadow var(--rg-transition);
}

[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
  border-color: var(--rg-primary);
  box-shadow: 0 0 0 3px rgba(66, 99, 235, 0.13);
}

[data-testid="stRadio"] label {
  padding: 0.48rem 0.62rem;
  border-radius: 11px;
  transition: background var(--rg-transition), color var(--rg-transition), transform var(--rg-transition);
}

[data-testid="stRadio"] label:hover {
  background: #f1f5fb;
}

[data-testid="stRadio"] label:has(input:checked) {
  background: #edf1ff;
  color: var(--rg-primary);
  font-weight: 650;
}

[data-testid="stRadio"] label:has(input:focus-visible),
[data-testid="stButton"] button:focus-visible,
[data-testid="stPopover"] button:focus-visible {
  outline: 3px solid rgba(66, 99, 235, 0.38);
  outline-offset: 2px;
}

[data-testid="stButton"] button,
[data-testid="stPopover"] button {
  min-height: 2.55rem;
  border-radius: 12px;
  transition: background var(--rg-transition), border-color var(--rg-transition),
    box-shadow var(--rg-transition), transform var(--rg-transition);
}

[data-testid="stButton"] button[kind="primary"] {
  border-color: var(--rg-primary);
  background: var(--rg-primary);
  color: #ffffff;
  font-weight: 650;
}

[data-testid="stButton"] button[kind="primary"]:hover {
  border-color: #3453d1;
  background: #3453d1;
  box-shadow: 0 8px 18px rgba(66, 99, 235, 0.2);
}

[data-testid="stPopoverBody"] {
  border: 1px solid var(--rg-border);
  border-radius: 16px;
  box-shadow: 0 18px 48px rgba(23, 32, 51, 0.15);
  transform-origin: top right;
  animation: rg-pop-in 180ms ease-out both;
}

[data-testid="stExpander"] {
  border-color: var(--rg-border);
  border-radius: 14px;
  background: var(--rg-surface);
}

[data-testid="stToggle"] button[role="switch"] {
  transition: background var(--rg-transition), box-shadow var(--rg-transition);
}

[data-testid="stToggle"] button[role="switch"]:active > div {
  transform: scaleX(1.18);
}

[data-testid="stSpinner"] > div {
  border-top-color: var(--rg-primary) !important;
}

@keyframes rg-pop-in {
  from { opacity: 0; transform: translateY(-4px) scale(0.985); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

@media (hover: hover) and (pointer: fine) {
  [data-testid="stButton"] button:hover {
    transform: translateY(-1px);
  }
}

@media (max-width: 720px) {
  [data-testid="stAppViewContainer"] .main .block-container {
    padding: 1.1rem 1rem 3rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}
</style>
"""


def apply_theme():
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def render_sidebar(pages, component_count, dependency_count):
    with st.sidebar:
        st.markdown(
            """
            <div class="rg-brand">
              <span class="rg-brand-mark">RG</span>
              <div>
                <div class="rg-brand-name">RippleGuard</div>
                <div class="rg-brand-caption">Resilience workspace</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("WORKSPACE")
        page = st.radio(
            "Navigation",
            pages,
            key="navigation_page",
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("NETWORK SNAPSHOT")
        metric_col1, metric_col2 = st.columns(2)
        metric_col1.metric("Components", component_count)
        metric_col2.metric("Links", dependency_count)
        st.caption("Model outputs are scenario-based estimates.")

    return page


def render_app_header():
    with st.container(key="rg-topbar"):
        st.markdown(
            '<div class="rg-topbar-label">Infrastructure resilience / analysis</div>',
            unsafe_allow_html=True,
        )


def render_page_title(title, description, eyebrow="NETWORK INTELLIGENCE"):
    st.markdown(
        f'<div class="rg-eyebrow">{eyebrow}</div>',
        unsafe_allow_html=True,
    )
    st.title(title)
    st.markdown(
        f'<div class="rg-page-description">{description}</div>',
        unsafe_allow_html=True,
    )
