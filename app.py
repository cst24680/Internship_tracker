from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import database as db
import ml_model as ml


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "indian_tech_career_intelligence_2026.csv"
STUDENT_FILE = ROOT / "intern final.csv"
STATUS_ORDER = ["Applied", "Interview Scheduled", "Selected", "Rejected"]
STATUS_LABELS = {
    "Applied": "Applied",
    "Interview Scheduled": "Interviewing",
    "Selected": "Selected",
    "Rejected": "Rejected",
}
COLORS = {
    "Applied": "#2563EB",
    "Interview Scheduled": "#D97706",
    "Selected": "#059669",
    "Rejected": "#DC2626",
}

st.set_page_config(page_title="InternTrack", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
    :root { color-scheme: light; }
    html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {
        background: #F3F6FB !important; color: #17243A !important;
    }
    [data-testid="stSidebar"] { background: #FFFFFF !important; border-right: 1px solid #D9E2EF; }
    [data-testid="stHeader"] { background: rgba(243,246,251,.96) !important; }
    .block-container { max-width: 1500px; padding-top: 1.6rem; }
    h1, h2, h3, p, label, [data-testid="stMarkdownContainer"] { color: #17243A; }
    [data-testid="stCaptionContainer"] { color: #52637B !important; }
    [data-testid="stMetric"] { background:#FFFFFF; border:1px solid #D9E2EF; border-radius:14px; padding:18px 20px; box-shadow:0 4px 14px rgba(22,46,82,.05); }
    [data-testid="stMetricLabel"] p { color:#52637B !important; font-weight:600; }
    [data-testid="stMetricValue"] { color:#12213A !important; }
    [data-testid="stDataFrame"] { background:#FFFFFF !important; border:1px solid #D9E2EF; border-radius:12px; overflow:hidden; }
    [data-testid="stDataFrame"] * { color:#17243A; }
    div[data-baseweb="select"] > div, input, textarea { background:#FFFFFF !important; color:#17243A !important; border-color:#B9C7DA !important; }
    span[data-baseweb="tag"] { background:#E7EFFC !important; color:#174EA6 !important; border:1px solid #B9CFF0; }
    button[kind="primary"] { background:#1D4ED8 !important; color:#FFFFFF !important; border-color:#1D4ED8 !important; }
    button[kind="secondary"] { color:#1D3557 !important; border-color:#C7D3E2 !important; }
    hr { border-color:#D9E2EF !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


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
def load_students():
    return pd.read_csv(STUDENT_FILE)


@st.cache_resource
def load_model():
    return ml.train_selection_model(str(STUDENT_FILE))


def chart_layout(fig, height=330):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"family": "Arial, sans-serif", "color": "#263852", "size": 13},
        margin={"l": 16, "r": 16, "t": 24, "b": 20},
        height=height,
        legend={"font": {"color": "#263852"}},
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E5EAF2", zeroline=False, tickfont={"color": "#40516A"})
    fig.update_yaxes(showgrid=True, gridcolor="#E5EAF2", zeroline=False, tickfont={"color": "#40516A"})
    return fig


def company_summary(applications):
    if applications.empty:
        return pd.DataFrame(columns=["Company", "Applied", "Interviewing", "Selected", "Rejected", "Total"])
    counts = applications.pivot_table(
        index="company_name", columns="status", values="id", aggfunc="count", fill_value=0
    )
    for status in STATUS_ORDER:
        if status not in counts.columns:
            counts[status] = 0
    counts = counts[STATUS_ORDER].rename(columns=STATUS_LABELS)
    counts["Total"] = counts.sum(axis=1)
    counts.index.name = "Company"
    return counts.sort_values("Total", ascending=False).reset_index()


db.init_db()
applications = db.get_all_applications()
market = load_market_data()
students = load_students()

with st.sidebar:
    st.markdown("# InternTrack")
    st.caption("Internship application dashboard")
    page = st.radio("Navigate", ["Overview", "Analytics", "Opportunities", "Skills", "AI Predictor"], label_visibility="collapsed")
    st.divider()
    cities = sorted(market["location_city"].dropna().astype(str).unique()) if "location_city" in market else []
    modes = sorted(market["work_mode"].dropna().astype(str).unique()) if "work_mode" in market else []
    selected_cities = st.multiselect("City", cities, default=cities[:4])
    selected_modes = st.multiselect("Work mode", modes, default=modes)

filtered_market = market.copy()
if "location_city" in filtered_market:
    filtered_market = filtered_market[filtered_market["location_city"].isin(selected_cities)]
if "work_mode" in filtered_market:
    filtered_market = filtered_market[filtered_market["work_mode"].isin(selected_modes)]

st.title("InternTrack")
st.caption("Internship applications and outcomes at a glance")

if page == "Overview":
    summary = company_summary(applications)
    n_apps = len(applications)
    n_selected = int((applications["status"] == "Selected").sum()) if n_apps else 0
    n_interviewing = int((applications["status"] == "Interview Scheduled").sum()) if n_apps else 0
    n_companies = applications["company_name"].nunique() if n_apps else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Applications tracked", f"{n_apps:,}")
    m2.metric("Companies", f"{n_companies:,}")
    m3.metric("Interviewing", f"{n_interviewing:,}")
    m4.metric("Selected", f"{n_selected:,}")

    st.subheader("Applications by company")
    st.caption("Each row shows how many tracked student applications are in each stage.")
    st.dataframe(summary, use_container_width=True, hide_index=True, height=min(480, 38 + 36 * max(len(summary), 1)))

    if not applications.empty:
        left, right = st.columns(2)
        with left:
            st.subheader("Application outcomes")
            status_counts = applications["status"].value_counts().reindex(STATUS_ORDER, fill_value=0).rename(index=STATUS_LABELS)
            fig = px.bar(x=status_counts.index, y=status_counts.values, color=status_counts.index,
                         color_discrete_map={STATUS_LABELS[k]: v for k, v in COLORS.items()}, labels={"x": "Status", "y": "Applications"})
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with right:
            st.subheader("Applications per company")
            per_company = summary.sort_values("Total", ascending=True)
            fig = px.bar(per_company, x="Total", y="Company", orientation="h", color_discrete_sequence=["#2563EB"])
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
    else:
        st.info("No application records yet. Add records to the database to see company counts.")

elif page == "Analytics":
    st.subheader("Application outcomes")
    summary = company_summary(applications)
    if summary.empty:
        st.info("No application records are available yet.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Status by company**")
            status_cols = [STATUS_LABELS[s] for s in STATUS_ORDER]
            fig = go.Figure()
            for status in STATUS_ORDER:
                label = STATUS_LABELS[status]
                fig.add_bar(name=label, x=summary["Company"], y=summary[label], marker_color=COLORS[status])
            fig.update_layout(barmode="stack", xaxis_title="Company", yaxis_title="Applications")
            st.plotly_chart(chart_layout(fig, 380), use_container_width=True)
        with c2:
            st.markdown("**Selection rate by company**")
            rates = summary[["Company", "Selected", "Total"]].copy()
            rates["Selection rate"] = (rates["Selected"] / rates["Total"] * 100).round(1)
            fig = px.bar(rates.sort_values("Selection rate"), x="Selection rate", y="Company", orientation="h", color_discrete_sequence=["#059669"])
            fig.update_xaxes(range=[0, 100], title="Selected (%)")
            st.plotly_chart(chart_layout(fig, 380), use_container_width=True)
        st.dataframe(summary, use_container_width=True, hide_index=True)

elif page == "Opportunities":
    st.subheader("Internship opportunities")
    search = st.text_input("Search roles, companies, or skills", placeholder="Type to search")
    view = filtered_market.copy()
    if search:
        searchable = [c for c in ["company_name", "job_title", "skills_extracted"] if c in view]
        if searchable:
            mask = pd.Series(False, index=view.index)
            for col in searchable:
                mask |= view[col].astype(str).str.contains(search, case=False, na=False)
            view = view[mask]
    columns = [c for c in ["company_name", "job_title", "location_city", "work_mode", "stipend_amount", "application_deadline"] if c in view]
    st.dataframe(view[columns], use_container_width=True, hide_index=True)

elif page == "Skills":
    st.subheader("Skills in demand")
    if "skills_extracted" in filtered_market:
        skills = filtered_market["skills_extracted"].dropna().astype(str).str.split(", ").explode().value_counts().head(15).sort_values()
        fig = px.bar(x=skills.values, y=skills.index, orientation="h", labels={"x": "Internship listings", "y": "Skill"}, color_discrete_sequence=["#2563EB"])
        st.plotly_chart(chart_layout(fig, 520), use_container_width=True)
    else:
        st.info("Skill data is not available in this dataset.")

elif page == "AI Predictor":
    st.subheader("Selection probability estimate")
    st.caption("Adjust the profile values to see the model estimate.")
    left, right = st.columns(2)
    with left:
        cgpa = st.slider("CGPA", 5.0, 10.0, 8.3, 0.1)
        skills_score = st.slider("Technical skills score", 1, 10, 8)
        projects = st.slider("Projects completed", 0, 5, 3)
        prior = st.slider("Prior internships", 0, 3, 1)
        coding = st.slider("Coding test score", 1, 10, 7)
        interview = st.slider("Interview score", 1, 10, 8)
        backlogs = st.selectbox("Active backlogs", [0, 1, 2, 3, 4, 5])
    model, model_accuracy, _ = load_model()
    probability = ml.predict_probability(model, [cgpa, skills_score, projects, prior, coding, interview, backlogs])
    with right:
        st.metric("Estimated selection probability", f"{probability:.1f}%")
        st.progress(min(max(int(probability), 0), 100))
        st.caption(f"Model accuracy on its validation split: {model_accuracy:.1f}%")
