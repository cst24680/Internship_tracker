
from pathlib import Path
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "indian_tech_career_intelligence_2026.csv"
APPLICATION_DATA_FILE = ROOT / "application_status_counts.csv"
STATUS_ORDER = ["Applied", "Interview Scheduled", "Selected", "Rejected"]
STATUS_LABELS = {
    "Applied": "Applied",
    "Interview Scheduled": "Interviewing",
    "Selected": "Selected",
    "Rejected": "Rejected",
}
COLORS = {
    "Applied": "#60A5FA",
    "Interview Scheduled": "#FBBF24",
    "Selected": "#34D399",
    "Rejected": "#FB7185",
}
THEMES = {
    "Dark": {"bg": "#0B1220", "sidebar": "#101927", "surface": "#141F2E", "surface_alt": "#121B29", "text": "#E7EDF6", "muted": "#A4B1C3", "border": "#2B3A50", "field": "#292A2B", "grid": "#263449", "chart_template": "plotly_dark"},
    "Light": {"bg": "#F3F6FA", "sidebar": "#FFFFFF", "surface": "#FFFFFF", "surface_alt": "#F8FAFD", "text": "#17243A", "muted": "#53647A", "border": "#D4DEEA", "field": "#FFFFFF", "grid": "#E2E8F0", "chart_template": "plotly_white"},
}

st.set_page_config(page_title="InternTrack", page_icon="IT", layout="wide")

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Dark"

THEME = THEMES[st.session_state.theme_mode]

theme_variables = (
    f":root {{ color-scheme:{st.session_state.theme_mode.lower()}; --bg:{THEME['bg']}; "
    f"--sidebar:{THEME['sidebar']}; --surface:{THEME['surface']}; --surface-alt:{THEME['surface_alt']}; "
    f"--text:{THEME['text']}; --muted:{THEME['muted']}; --border:{THEME['border']}; "
    f"--field:{THEME['field']}; --grid:{THEME['grid']}; }}"
)

theme_css = """
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background:var(--bg) !important; color:var(--text) !important; }
[data-testid="stSidebar"] { background:var(--sidebar) !important; border-right:1px solid var(--border); }
[data-testid="stHeader"] { background:var(--bg) !important; height:1.2rem; min-height:1.2rem; }
[data-testid="stAppDeployButton"] { display:none !important; }
.block-container { max-width:1440px; padding-top:.1rem !important; padding-bottom:1.5rem !important; }
h1,h2,h3,h4,p,label,[data-testid="stMarkdownContainer"] { color:var(--text); }
h1 { letter-spacing:-.035em; font-weight:750; } h2,h3 { letter-spacing:-.02em; }
[data-testid="stCaptionContainer"] { color:var(--muted) !important; }
[data-testid="stMetric"] { background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:18px 20px; box-shadow:0 8px 24px rgba(0,0,0,.12); }
[data-testid="stMetricLabel"] p { color:var(--muted) !important; font-weight:600; } [data-testid="stMetricValue"] { color:var(--text) !important; }
[data-testid="stDataFrame"] { background:var(--surface-alt) !important; border:1px solid var(--border); border-radius:12px; overflow:hidden; }
[data-testid="stDataFrame"] * { color:var(--text); }
div[data-baseweb="select"] > div,input,textarea { background:var(--field) !important; color:var(--text) !important; border-color:var(--border) !important; }
section[data-testid="stSidebar"] div[data-baseweb="select"] > div { min-height:48px; background:var(--field) !important; color:var(--text) !important; border:1px solid var(--border) !important; border-radius:10px !important; }
section[data-testid="stSidebar"] [data-testid="stDateInput"] input { min-height:48px; background:var(--field) !important; color:var(--text) !important; border:1px solid var(--border) !important; border-radius:10px !important; }
section[data-testid="stSidebar"] div[data-baseweb="select"] input { min-height:0 !important; height:1.5rem !important; background:transparent !important; border:0 !important; border-radius:0 !important; box-shadow:none !important; padding:0 !important; }
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color:var(--text) !important; font-weight:500; }
section[data-testid="stSidebar"] [data-testid="stDateInput"] button { color:var(--text) !important; }
span[data-baseweb="tag"] { background:#17486A !important; color:#D8F1FF !important; border:1px solid #2879A8; }
button[kind="primary"] { background:#168CC2 !important; color:#FFFFFF !important; border-color:#168CC2 !important; }
button[kind="secondary"] { background:var(--surface) !important; color:var(--text) !important; border-color:var(--border) !important; }
button:hover { border-color:#38BDF8 !important; } hr { border-color:var(--border) !important; }
.hero-banner { background:linear-gradient(115deg,#173B5D,#1C4A70); border-left:6px solid #D1AE58; border-radius:15px; padding:20px 28px; margin:8px 0 14px; }
.hero-banner h1 { margin:0; color:#F7FAFF !important; font-size:2.2rem; }
.hero-banner p { margin:.5rem 0 0; color:#D9E6F4 !important; font-size:1.02rem; }
div[data-testid="stRadio"] > label { display:none; }
div[data-testid="stRadio"] div[role="radiogroup"] { display:flex; flex-wrap:nowrap; gap:0; border-bottom:1px solid var(--border); }
div[data-testid="stRadio"] div[role="radiogroup"] label { color:var(--muted) !important; padding:10px 12px 9px; margin:0; border-bottom:3px solid transparent; border-radius:0; white-space:nowrap; }
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) { color:var(--text) !important; border-bottom-color:#E34C70; }
div[data-testid="stRadio"] { margin-bottom:-10px; }
[role="listbox"],[role="option"],[data-baseweb="popover"] { background:var(--surface) !important; color:var(--text) !important; }
[role="option"]:hover { background:var(--surface_alt) !important; }
[data-baseweb="calendar"] { background:var(--surface) !important; color:var(--text) !important; }
"""

st.markdown(f"<style>{theme_variables}{theme_css}</style>", unsafe_allow_html=True)


@st.cache_data
def load_market_data():
    frame = pd.read_csv(DATA_FILE)

    if "employment_type" in frame.columns:
        frame = frame[frame["employment_type"].astype(str).str.lower().eq("internship")].copy()

    for column in ["posted_date", "application_deadline"]:
        if column in frame.columns:
            frame[column] = pd.to_datetime(frame[column], dayfirst=True, errors="coerce")

    return frame


@st.cache_data
def load_application_counts():
    frame = pd.read_csv(APPLICATION_DATA_FILE)

    frame["application_count"] = pd.to_numeric(
        frame["application_count"], errors="coerce"
    ).fillna(0).clip(lower=0).astype(int)

    frame["company_name"] = frame["company_name"].fillna("Unknown company")
    frame["status"] = frame["status"].fillna("Applied")

    return frame


def chart_layout(fig, height=330):
    fig.update_layout(
        template=THEME["chart_template"],
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font={"family": "Arial, sans-serif", "color": THEME["text"], "size": 13},
        margin={"l": 16, "r": 16, "t": 24, "b": 20},
        height=height,
        legend={"font": {"color": THEME["text"]}},
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor=THEME["grid"],
        zeroline=False,
        tickfont={"color": THEME["muted"]},
        title_font={"color": THEME["text"]}
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=THEME["grid"],
        zeroline=False,
        tickfont={"color": THEME["muted"]},
        title_font={"color": THEME["text"]}
    )

    return fig


def company_summary(applications):
    if applications.empty:
        return pd.DataFrame(
            columns=["Company", "Applied", "Interviewing", "Selected", "Rejected", "Total"]
        )

    counts = applications.pivot_table(
        index="company_name",
        columns="status",
        values="application_count",
        aggfunc="sum",
        fill_value=0
    )

    for status in STATUS_ORDER:
        if status not in counts.columns:
            counts[status] = 0

    counts = counts[STATUS_ORDER].rename(columns=STATUS_LABELS)
    counts["Total"] = counts.sum(axis=1)
    counts.index.name = "Company"

    return counts.sort_values("Total", ascending=False).reset_index()


applications = load_application_counts()
market = load_market_data()

nav_col, theme_col = st.columns([0.84, 0.16], gap="small")

with nav_col:
    page = st.radio(
        "Sections",
        ["Overview", "Analytics", "Opportunities", "Skills", "Hiring Trends"],
        horizontal=True,
        label_visibility="collapsed",
        key="page_navigation",
    )

with theme_col:
    st.selectbox(
        "Theme",
        ["Dark", "Light"],
        label_visibility="collapsed",
        key="theme_mode"
    )

st.markdown(
    '<div class="hero-banner"><h1>InternTrack</h1><p><strong>CHRIST University Internship Cell</strong><br>Internship Applications &amp; Company Insights</p></div>',
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown("### Dashboard Filters")

    cities = sorted(market["location_city"].dropna().astype(str).unique()) if "location_city" in market else []
    modes = sorted(market["work_mode"].dropna().astype(str).unique()) if "work_mode" in market else []
    domains = sorted(market["technical_domain"].dropna().astype(str).unique()) if "technical_domain" in market else []

    selected_city = st.selectbox(
        "Campus location",
        ["All locations"] + cities,
        index=0
    )

    selected_domain = st.selectbox(
        "Internship category",
        ["All categories"] + domains,
        index=0
    )

    selected_mode = st.selectbox(
        "Work mode",
        ["All work modes"] + modes,
        index=0
    )

    selected_status_labels = st.multiselect(
        "Application status",
        [STATUS_LABELS[s] for s in STATUS_ORDER],
        default=[STATUS_LABELS[s] for s in STATUS_ORDER]
    )

    selected_statuses = [
        status for status in STATUS_ORDER
        if STATUS_LABELS[status] in selected_status_labels
    ]

    posted_dates = market["posted_date"].dropna() if "posted_date" in market else pd.Series(dtype="datetime64[ns]")

    if not posted_dates.empty:
        date_default = (posted_dates.min().date(), posted_dates.max().date())
    else:
        date_default = (date.today(), date.today())

    posted_range = st.date_input(
        "Opportunity date range",
        value=date_default
    )


# --------------------------------------------------
# FILTERING SECTION
# --------------------------------------------------

filtered_market = market.copy()

if selected_city != "All locations" and "location_city" in filtered_market:
    filtered_market = filtered_market[
        filtered_market["location_city"] == selected_city
    ]

if selected_domain != "All categories" and "technical_domain" in filtered_market:
    filtered_market = filtered_market[
        filtered_market["technical_domain"] == selected_domain
    ]

if selected_mode != "All work modes" and "work_mode" in filtered_market:
    filtered_market = filtered_market[
        filtered_market["work_mode"] == selected_mode
    ]

if len(posted_range) == 2 and "posted_date" in filtered_market:
    range_start, range_end = posted_range

    filtered_market = filtered_market[
        filtered_market["posted_date"].dt.date.between(range_start, range_end)
    ]


# Application status filter
filtered_applications = applications[
    applications["status"].isin(selected_statuses)
].copy()


# CONNECT ALL FILTERS TO APPLICATION GRAPHS
market_filters_active = (
    selected_city != "All locations"
    or selected_domain != "All categories"
    or selected_mode != "All work modes"
    or tuple(posted_range) != tuple(date_default)
)

if market_filters_active:

    selected_companies = set(
        filtered_market["company_name"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.casefold()
    )

    filtered_applications = filtered_applications[
        filtered_applications["company_name"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.casefold()
        .isin(selected_companies)
    ]


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    summary = company_summary(filtered_applications)

    n_apps = int(filtered_applications["application_count"].sum())

    n_selected = int(
        filtered_applications.loc[
            filtered_applications["status"] == "Selected",
            "application_count"
        ].sum()
    )

    n_interviewing = int(
        filtered_applications.loc[
            filtered_applications["status"] == "Interview Scheduled",
            "application_count"
        ].sum()
    )

    n_companies = filtered_applications["company_name"].nunique() if n_apps else 0

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Applications tracked", f"{n_apps:,}")
    m2.metric("Companies", f"{n_companies:,}")
    m3.metric("Interviewing", f"{n_interviewing:,}")
    m4.metric("Selected", f"{n_selected:,}")

    st.subheader("Applications by company")

    st.caption("Each row shows how many tracked student applications are in each stage.")

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True,
        height=min(480, 38 + 36 * max(len(summary), 1))
    )

    if not filtered_applications.empty:

        left, right = st.columns(2)

        with left:
            st.subheader("Application outcomes")

            status_counts = (
                filtered_applications.groupby("status")["application_count"]
                .sum()
                .reindex(STATUS_ORDER, fill_value=0)
                .rename(index=STATUS_LABELS)
            )

            fig = px.bar(
                x=status_counts.index,
                y=status_counts.values,
                color=status_counts.index,
                color_discrete_map={
                    STATUS_LABELS[k]: v for k, v in COLORS.items()
                },
                labels={"x": "Status", "y": "Applications"}
            )

            st.plotly_chart(
                chart_layout(fig, 300),
                use_container_width=True
            )

        with right:
            st.subheader("Applications per company")

            per_company = summary.sort_values("Total", ascending=True)

            fig = px.bar(
                per_company,
                x="Total",
                y="Company",
                orientation="h",
                color="Company",
                color_discrete_sequence=px.colors.qualitative.Alphabet
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                chart_layout(fig, 300),
                use_container_width=True
            )

        pie_col, scatter_col = st.columns(2)

        with pie_col:
            st.subheader("Share by application status")

            status_data = status_counts.rename_axis("Status").reset_index(
                name="Applications"
            )

            pie_colors = {
                STATUS_LABELS[status]: color
                for status, color in COLORS.items()
            }

            fig = px.pie(
                status_data,
                names="Status",
                values="Applications",
                hole=0.56,
                color="Status",
                color_discrete_map=pie_colors
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            st.plotly_chart(
                chart_layout(fig, 340),
                use_container_width=True
            )

        with scatter_col:
            st.subheader("Company application outcomes")

            scatter_data = summary.copy()

            scatter_data["Selection rate"] = (
                scatter_data["Selected"] /
                scatter_data["Total"] * 100
            ).round(1)

            fig = px.scatter(
                scatter_data,
                x="Total",
                y="Selection rate",
                size="Total",
                color="Company",
                hover_data=[
                    "Applied",
                    "Interviewing",
                    "Selected",
                    "Rejected"
                ],
                size_max=42,
                color_discrete_sequence=px.colors.qualitative.Alphabet,
                labels={
                    "Total": "Applications",
                    "Selection rate": "Selected (%)"
                }
            )

            st.plotly_chart(
                chart_layout(fig, 340),
                use_container_width=True
            )

    else:
        st.info("No application counts match the selected status filter.")


# --------------------------------------------------
# ANALYTICS PAGE
# --------------------------------------------------

elif page == "Analytics":

    st.subheader("Application outcomes")

    summary = company_summary(filtered_applications)

    if summary.empty:
        st.info("No application counts match the selected status filter.")

    else:
        c1, c2 = st.columns(2)

        with c1:
            st.markdown("**Status by company**")

            fig = go.Figure()

            for status in STATUS_ORDER:
                label = STATUS_LABELS[status]

                fig.add_bar(
                    name=label,
                    x=summary["Company"],
                    y=summary[label],
                    marker_color=COLORS[status]
                )

            fig.update_layout(
                barmode="stack",
                xaxis_title="Company",
                yaxis_title="Applications"
            )

            st.plotly_chart(
                chart_layout(fig, 380),
                use_container_width=True
            )

        with c2:
            st.markdown("**Selection rate by company**")

            rates = summary[
                ["Company", "Selected", "Total"]
            ].copy()

            rates["Selection rate"] = (
                rates["Selected"] / rates["Total"] * 100
            ).round(1)

            fig = px.bar(
                rates.sort_values("Selection rate"),
                x="Selection rate",
                y="Company",
                orientation="h",
                color="Company",
                color_discrete_sequence=px.colors.qualitative.Alphabet
            )

            fig.update_layout(showlegend=False)

            fig.update_xaxes(
                range=[0, 100],
                title="Selected (%)"
            )

            st.plotly_chart(
                chart_layout(fig, 380),
                use_container_width=True
            )

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# OPPORTUNITIES PAGE
# --------------------------------------------------

elif page == "Opportunities":

    st.subheader("Internship opportunities")

    search = st.text_input(
        "Search roles, companies, or skills",
        placeholder="Type to search"
    )

    view = filtered_market.copy()

    if search:
        searchable = [
            c for c in ["company_name", "job_title", "skills_extracted"]
            if c in view
        ]

        if searchable:
            mask = pd.Series(False, index=view.index)

            for col in searchable:
                mask |= view[col].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )

            view = view[mask]

    columns = [
        c for c in [
            "company_name",
            "job_title",
            "location_city",
            "work_mode",
            "stipend_amount",
            "application_deadline"
        ]
        if c in view
    ]

    st.dataframe(
        view[columns],
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# SKILLS PAGE
# --------------------------------------------------

elif page == "Skills":

    st.subheader("Skills in demand")

    if "skills_extracted" in filtered_market:

        skills = (
            filtered_market["skills_extracted"]
            .dropna()
            .astype(str)
            .str.split(", ")
            .explode()
            .value_counts()
            .head(15)
            .sort_values()
        )

        skill_data = skills.rename_axis("Skill").reset_index(
            name="Listings"
        )

        fig = px.bar(
            skill_data,
            x="Listings",
            y="Skill",
            orientation="h",
            labels={
                "x": "Internship listings",
                "y": "Skill"
            },
            color="Skill",
            color_discrete_sequence=px.colors.qualitative.Alphabet
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            chart_layout(fig, 520),
            use_container_width=True
        )

    else:
        st.info("Skill data is not available in this dataset.")


# --------------------------------------------------
# HIRING TRENDS PAGE
# --------------------------------------------------

elif page == "Hiring Trends":

    st.subheader("Internship hiring trends")

    if filtered_market.empty:

        st.info("No internship listings match the selected filters.")

    else:

        trend_left, trend_right = st.columns(2)

        with trend_left:

            st.markdown("**Companies with the most listings**")

            top_companies = (
                filtered_market["company_name"]
                .value_counts()
                .head(12)
                .sort_values()
            )

            company_data = top_companies.rename_axis(
                "Company"
            ).reset_index(name="Listings")

            fig = px.bar(
                company_data,
                x="Listings",
                y="Company",
                orientation="h",
                labels={
                    "x": "Listings",
                    "y": "Company"
                },
                color="Company",
                color_discrete_sequence=px.colors.qualitative.Alphabet
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                chart_layout(fig, 420),
                use_container_width=True
            )

        with trend_right:

            st.markdown("**Listings over time**")

            dated = filtered_market.dropna(
                subset=["posted_date"]
            ).copy()

            if dated.empty:

                st.info("Posting dates are unavailable for these listings.")

            else:

                dated["Month"] = (
                    dated["posted_date"]
                    .dt.to_period("M")
                    .astype(str)
                )

                monthly = dated.groupby("Month").size().reset_index(
                    name="Listings"
                )

                fig = px.line(
                    monthly,
                    x="Month",
                    y="Listings",
                    markers=True,
                    color_discrete_sequence=["#38BDF8"]
                )

                fig.update_traces(line={"width": 3})

                st.plotly_chart(
                    chart_layout(fig, 420),
                    use_container_width=True
                )

        if "stipend_amount" in filtered_market and "technical_domain" in filtered_market:

            st.markdown("**Typical stipend by internship category**")

            stipends = filtered_market.groupby(
                "technical_domain",
                as_index=False
            )["stipend_amount"].median()

            stipends = stipends.sort_values("stipend_amount")

            fig = px.bar(
                stipends,
                x="stipend_amount",
                y="technical_domain",
                orientation="h",
                color="technical_domain",
                labels={
                    "stipend_amount": "Median monthly stipend",
                    "technical_domain": "Category"
                },
                color_discrete_sequence=px.colors.qualitative.Alphabet
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                chart_layout(fig, 440),
                use_container_width=True
            )
