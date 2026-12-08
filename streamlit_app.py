import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------- Page setup ---------------------------
st.set_page_config(
    page_title="Job Market & Recruitment Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = Path(__file__).parent / "JobLens_52K_With_Category_Nulls.csv"

# --------------------------- Styling ---------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: radial-gradient(circle at 10% 0%, #172a43 0%, #0b1220 42%, #080e19 100%); color: #f3f6fb; }
    [data-testid="stHeader"] { background: rgba(8,14,25,0.85); }
    [data-testid="stSidebar"] { background: #101b2c; border-right: 1px solid #263a54; }
    [data-testid="stSidebar"] * { color: #e8eef7; }
    .hero {
        background: linear-gradient(110deg, #101c2e, #172b43);
        border: 1px solid #314967; border-left: 5px solid #f4a900;
        border-radius: 13px; padding: 18px 22px; margin-bottom: 14px;
        box-shadow: 0 8px 25px rgba(0,0,0,.22);
    }
    .hero h1 { font-size: clamp(23px, 3vw, 34px); margin: 0; color: #f7f9fc; font-weight: 800; }
    .hero p { color: #9fb4cb; margin: 5px 0 0 0; font-size: 13px; }
    .section-label { color: #8eb9dc; font-size: 12px; letter-spacing: 1.4px; text-transform: uppercase; font-weight: 700; margin: 6px 0 10px; }
    .metric-card {
        background: linear-gradient(145deg, #263548, #1c2939);
        border: 1px solid #40546b; border-top: 3px solid #17b8e8;
        border-radius: 11px; padding: 15px 17px; min-height: 94px;
        box-shadow: 0 5px 18px rgba(0,0,0,.22);
    }
    .metric-label { color: #c0cbd8; font-size: 13px; margin-bottom: 7px; }
    .metric-value { color: #ffffff; font-size: 27px; font-weight: 800; line-height: 1.1; }
    .panel {
        background: rgba(20,31,48,.88); border: 1px solid #344a63;
        border-radius: 12px; padding: 12px 14px 4px; margin-bottom: 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,.20);
    }
    .panel-title { font-size: 16px; color: #f4f7fb; font-weight: 700; text-align: center; margin: 0 0 4px; }
    div[data-testid="stSelectbox"] label, div[data-testid="stMultiSelect"] label { color: #a9c6df !important; font-weight: 600; }
    .small-note { color: #8da2b8; font-size: 11px; }
    div[data-testid="stDataFrame"] { border: 1px solid #344a63; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] { color: #b9cce0; }
    .stTabs [aria-selected="true"] { color: #29c7e8 !important; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e8eef7", family="Inter"),
    margin=dict(l=20, r=20, t=35, b=25),
    legend=dict(font=dict(color="#dbe6f2")),
)
PALETTE = ["#16b5e9", "#f4ad18", "#328ac7", "#19c59a", "#9a7bea", "#ed6aa7", "#e88b1b"]

# --------------------------- Data loading ---------------------------
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    text_cols = ["job_title", "company", "location", "experience", "employment_type",
                 "work_mode", "skills", "education", "industry", "job_level", "department"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()
            df.loc[df[col].eq(""), col] = "Unknown"
    for col in ["salary_min_lpa", "salary_max_lpa", "applications"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "posted_date" in df.columns:
        df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce")
    return df

if not DATA_FILE.exists():
    st.error("Dataset file not found. Upload JobLens_52K_With_Category_Nulls.csv to the same GitHub repository folder as streamlit_app.py.")
    st.stop()

df = load_data(DATA_FILE)

# --------------------------- Helpers ---------------------------
def fmt_num(value):
    if pd.isna(value):
        return "N/A"
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value/1_000:.1f}K"
    return f"{value:,.0f}"

def metric(label, value, accent="#17b8e8"):
    st.markdown(
        f'<div class="metric-card" style="border-top-color:{accent}">'
        f'<div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True
    )

def panel_title(title):
    st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)

def chart_theme(fig, height=300):
    fig.update_layout(**PLOT_LAYOUT, height=height)
    fig.update_xaxes(showgrid=False, zeroline=False, title_font=dict(color="#dbe6f2"))
    fig.update_yaxes(showgrid=True, gridcolor="rgba(145,165,190,.12)", zeroline=False, title_font=dict(color="#dbe6f2"))
    return fig

# --------------------------- Header and navigation ---------------------------
page = st.sidebar.radio("DASHBOARD PAGES", ["01  |  Recruitment Overview", "02  |  Salary & Skills Deep Dive"])
st.sidebar.markdown("---")
st.sidebar.markdown("### About this dashboard")
st.sidebar.caption("Interactive analysis of job postings, hiring patterns, salary ranges, skills and recruitment demand.")
st.sidebar.caption(f"Dataset rows: {len(df):,}")

if page.startswith("01"):
    st.markdown('<div class="hero"><h1>📊 Job Market & Recruitment Overview</h1><p>Explore hiring demand, work modes, experience levels and job opportunities.</p></div>', unsafe_allow_html=True)

    # Top-level filters
    f1, f2, f3 = st.columns(3)
    locations = sorted(df["location"].dropna().unique().tolist())
    experiences = sorted(df["experience"].dropna().unique().tolist())
    modes = sorted(df["work_mode"].dropna().unique().tolist())
    with f1:
        selected_location = st.selectbox("Location", ["All"] + locations, key="overview_location")
    with f2:
        selected_experience = st.selectbox("Experience", ["All"] + experiences, key="overview_experience")
    with f3:
        selected_mode = st.selectbox("Work mode", ["All"] + modes, key="overview_mode")

    data = df.copy()
    if selected_location != "All": data = data[data["location"] == selected_location]
    if selected_experience != "All": data = data[data["experience"] == selected_experience]
    if selected_mode != "All": data = data[data["work_mode"] == selected_mode]

    total_jobs = len(data)
    remote_pct = (data["work_mode"].eq("Remote").mean() * 100) if total_jobs else 0
    total_apps = data["applications"].sum(min_count=1)
    avg_max_salary = data["salary_max_lpa"].mean()

    st.markdown('<div class="section-label">Recruitment snapshot</div>', unsafe_allow_html=True)
    k = st.columns(4)
    with k[0]: metric("Total Jobs", fmt_num(total_jobs), "#f4ad18")
    with k[1]: metric("Remote Jobs %", f"{remote_pct:.2f}%", "#19c59a")
    with k[2]: metric("Total Applications", fmt_num(total_apps), "#8c7bea")
    with k[3]: metric("Avg. Maximum Salary (LPA)", f"{avg_max_salary:.2f}" if pd.notna(avg_max_salary) else "N/A", "#ed6aa7")

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Top Hiring Industries")
        industry = data[data["industry"] != "Unknown"].groupby("industry").size().nlargest(7).sort_values()
        if len(industry):
            fig = px.bar(x=industry.values, y=industry.index, orientation="h", text=industry.values,
                         color_discrete_sequence=["#17b8e8"], labels={"x":"Total Jobs", "y":"Industry"})
            fig.update_traces(texttemplate="%{x:,.0f}", textposition="inside", insidetextfont=dict(color="white"))
            st.plotly_chart(chart_theme(fig, 300), use_container_width=True)
        else: st.info("No industry data for the selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Jobs by Work Mode")
        work = data["work_mode"].value_counts()
        if len(work):
            fig = px.pie(values=work.values, names=work.index, hole=.48, color_discrete_sequence=["#77b7e4","#f4ad18","#328ac7","#19c59a"])
            fig.update_traces(textposition="outside", textinfo="value+percent", texttemplate="%{value:.2s} (%{percent})")
            st.plotly_chart(chart_theme(fig, 300), use_container_width=True)
        else: st.info("No work-mode data for the selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Openings by Experience Level")
        level_order = ["Entry Level", "Mid Level", "Senior Level"]
        exp_counts = data["job_level"].value_counts().reindex(level_order).dropna()
        if len(exp_counts) == 0: exp_counts = data["job_level"].value_counts()
        if len(exp_counts):
            fig = px.bar(x=exp_counts.index, y=exp_counts.values, text=exp_counts.values, color_discrete_sequence=["#e99a19"])
            fig.update_traces(texttemplate="%{y:,.0f}", textposition="outside")
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Total Jobs")
            st.plotly_chart(chart_theme(fig, 290), use_container_width=True)
        else: st.info("No experience-level data for the selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Job Posting Details")
        cols = ["company", "job_title", "location", "salary_max_lpa", "applications"]
        view = data[cols].copy().rename(columns={"salary_max_lpa":"Max Salary (LPA)", "applications":"Applications"})
        view = view.sort_values("Applications", ascending=False, na_position="last").head(100)
        st.dataframe(view, use_container_width=True, height=265, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<p class="small-note">All figures are calculated from the selected rows in the uploaded dataset. Missing category values are shown as “Unknown”.</p>', unsafe_allow_html=True)

else:
    st.markdown('<div class="hero"><h1>💼 Salary & Skills Benchmark Deep Dive</h1><p>Compare salary benchmarks, education requirements, departments and in-demand skills.</p></div>', unsafe_allow_html=True)

    # Sidebar filters for deep dive
    st.sidebar.markdown("### Filters & slicers")
    departments = sorted(df["department"].unique().tolist())
    educations = sorted(df["education"].unique().tolist())
    job_levels = sorted(df["job_level"].unique().tolist())
    selected_departments = st.sidebar.multiselect("Departments", departments, default=departments)
    selected_education = st.sidebar.multiselect("Education", educations, default=educations)
    selected_levels = st.sidebar.multiselect("Job level", job_levels, default=job_levels)

    data = df[
        df["department"].isin(selected_departments) &
        df["education"].isin(selected_education) &
        df["job_level"].isin(selected_levels)
    ].copy()

    avg_min = data["salary_min_lpa"].mean()
    avg_apps = data["applications"].mean()
    avg_max = data["salary_max_lpa"].mean()
    hybrid_pct = data["work_mode"].eq("Hybrid").mean() * 100 if len(data) else 0

    st.markdown('<div class="section-label">Salary & skills snapshot</div>', unsafe_allow_html=True)
    k = st.columns(4)
    with k[0]: metric("Avg. Minimum Salary (LPA)", f"{avg_min:.2f}" if pd.notna(avg_min) else "N/A", "#f4ad18")
    with k[1]: metric("Avg. Applications", fmt_num(avg_apps), "#19c59a")
    with k[2]: metric("Avg. Maximum Salary (LPA)", f"{avg_max:.2f}" if pd.notna(avg_max) else "N/A", "#17b8e8")
    with k[3]: metric("Hybrid Jobs %", f"{hybrid_pct:.2f}%", "#ed6aa7")

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Salary Benchmark by Job Role")
        salary = data.groupby("job_title", as_index=False)["salary_max_lpa"].mean().dropna()
        salary = salary.sort_values("salary_max_lpa", ascending=False).head(12).sort_values("salary_max_lpa")
        if len(salary):
            fig = px.bar(salary, x="salary_max_lpa", y="job_title", orientation="h", text="salary_max_lpa",
                         color_discrete_sequence=["#19c653"], labels={"salary_max_lpa":"Average Max Salary (LPA)", "job_title":""})
            fig.update_traces(texttemplate="%{x:.2f}", textposition="outside")
            st.plotly_chart(chart_theme(fig, 340), use_container_width=True)
        else: st.info("No salary data for the selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_title("Job Openings by Education")
        edu = data["education"].value_counts().head(8)
        if len(edu):
            fig = px.pie(values=edu.values, names=edu.index, hole=.48, color_discrete_sequence=PALETTE)
            fig.update_traces(textposition="outside", textinfo="percent+label")
            st.plotly_chart(chart_theme(fig, 340), use_container_width=True)
        else: st.info("No education data for the selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_title("Most Requested Skills")
    skill_series = data["skills"].fillna("").astype(str).str.split(",").explode().str.strip()
    skill_series = skill_series[~skill_series.isin(["", "Unknown", "nan", "None"])]
    skill_counts = skill_series.value_counts().head(12).sort_values()
    if len(skill_counts):
        fig = px.bar(x=skill_counts.values, y=skill_counts.index, orientation="h", text=skill_counts.values,
                     color_discrete_sequence=["#20c8d0"], labels={"x":"Job postings mentioning skill", "y":"Skill"})
        fig.update_traces(texttemplate="%{x:,.0f}", textposition="outside")
        st.plotly_chart(chart_theme(fig, 390), use_container_width=True)
    else: st.info("No skills data for the selected filters.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<p class="small-note">Skill counts represent the number of job-posting rows in which each skill appears. Salary values are averages of the dataset salary fields, in LPA.</p>', unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div style="text-align:center;color:#71869d;font-size:11px;padding:4px">Job Market & Recruitment Analytics · Built with Python, Streamlit, Pandas and Plotly</div>', unsafe_allow_html=True)
