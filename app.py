"""HR Analytics | Njood Alsaeed | Synthetic data portfolio project."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="HR Analytics | Njood Alsaeed", page_icon="📊", layout="wide")
PURPLE = "#8064A2"
COLORS = ["#8064A2", "#D8A7C7", "#B8A1D9", "#E8B7C8", "#AFA0C8"]
DEPARTMENTS = ["IT", "HR", "Finance", "Marketing", "Operations"]
PALETTE = dict(zip(DEPARTMENTS, COLORS))


def make_data():
    # Reproduce the final notebook's separate synthetic examples.
    rng = np.random.RandomState(42)
    workforce = pd.DataFrame({
        "employee_id": range(1, 201),
        "department": rng.choice(DEPARTMENTS, 200),
        "experience_years": rng.randint(1, 16, 200),
    })
    workforce["performance_score"] = np.clip(np.round(workforce.experience_years / 3 + rng.normal(1, .5, 200)), 1, 5).astype(int)
    workforce["satisfaction"] = rng.randint(1, 6, 200)
    complaints = pd.DataFrame({"department": DEPARTMENTS, "complaints": [25, 18, 12, 30, 15], "employees": [40, 35, 30, 50, 45]})
    complaints["rate"] = 100 * complaints.complaints / complaints.employees
    privacy = pd.DataFrame({"Performance level": ["Low", "Medium", "High"], "Employees": [10, 15, 15], "Complaints": [12, 8, 5]})
    allowed = privacy.Employees > 10
    privacy["Rate per 100"] = (100 * privacy.Complaints / privacy.Employees).where(allowed)
    privacy["Complaints"] = privacy.Complaints.where(allowed)
    privacy["Status"] = np.where(allowed, "Published", "Withheld")
    monthly = [8, 10, 12, 9, 11, 15, 18, 16, 10, 9, 8, 11]
    boosts = {"2024-10": .29, "2025-02": .18, "2025-10": .29}
    dates = pd.date_range("2023-01-01", periods=36, freq="MS")
    hires = pd.DataFrame({"date": dates, "year": dates.year, "month": dates.month})
    hires["baseline"] = [monthly[d.month-1] * 1.069**(d.year-2023) for d in dates]
    hires["new_hires"] = [round(b * (1 + boosts.get(d.strftime("%Y-%m"), 0))) for d, b in zip(dates, hires.baseline)]
    hires["excess"] = 100 * (hires.new_hires - hires.baseline) / hires.baseline
    hires["month_name"] = dates.strftime("%b")
    scores = pd.DataFrame({"department": DEPARTMENTS[:4], "2024": [4.5, 4.3, 3.9, 3.7], "2025": [4.6, 4.4, 4.0, 3.8], "employees_2024": [40, 35, 15, 10], "employees_2025": [15, 15, 35, 35]})
    raw = pd.DataFrame({"department": ["IT", "HR", "Fin", "Marketing", "Operations"], "experience_years": [5., 3., 8., 99., 6.], "performance_score": [4, 3, 5, 3, 4], "satisfaction": [np.nan, 3, 4, 2, 4]})
    raw["employee_id"] = range(1, 6)
    raw = pd.concat([raw, raw.iloc[[1]]], ignore_index=True)
    clean = raw.drop_duplicates().copy()
    clean["department"] = clean.department.replace("Fin", "Finance")
    return workforce, complaints, privacy, hires, scores, raw, clean


def weighted(scores, year):
    return (scores[year] * scores[f"employees_{year}"]).sum() / scores[f"employees_{year}"].sum()


def show(fig, key):
    fig.update_layout(template="plotly_white", font=dict(color="#372B45", size=13), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", margin=dict(l=16, r=20, t=48, b=18), legend_title_text="", hoverlabel=dict(bgcolor="white", font_color="#372B45"))
    fig.update_xaxes(gridcolor="#F0EBF5")
    fig.update_yaxes(gridcolor="#F0EBF5")
    st.plotly_chart(fig, use_container_width=True, key=key, theme=None)


workforce, complaints, privacy, hires, scores, raw, clean = make_data()
st.markdown("""<style>
[data-testid="stAppViewContainer"] {background:#F8F5FC;color:#372B45;}
[data-testid="stSidebar"] {background:#F0EAF7;}
[data-testid="stMetric"] {background:white;border:1px solid #E5DDED;border-radius:14px;padding:16px;}
[data-testid="stMetricValue"] {color:#8064A2;}
.hr-hero {background:linear-gradient(115deg,#5B437E,#8064A2,#B8A1D9);color:white;padding:28px 32px;border-radius:18px;margin-bottom:18px;}
.hr-hero h1 {color:white!important;margin:0;font-size:2.3rem;}
.hr-hero p {color:white;margin:8px 0 0;}
</style>
<div class="hr-hero"><h1>HR Analytics Dashboard</h1><p>Workforce Insights &amp; Data Storytelling</p><p>Njood Alsaeed · Data Analytics Portfolio</p></div>""", unsafe_allow_html=True)
st.caption("Synthetic datasets · Independent analytical examples · Not actual HR records")
with st.sidebar:
    st.header("Explore the dashboard")
    dept = st.multiselect("Departments (workforce & complaints)", DEPARTMENTS, default=DEPARTMENTS)
    years = st.multiselect("Recruitment years", [2023, 2024, 2025], default=[2023, 2024, 2025])
    st.caption("Department and year filters apply only to the relevant datasets. Satisfaction and data quality are separate case studies.")
    st.divider()
    st.markdown("**Developed by Njood Alsaeed**")
    st.caption("Python · Pandas · NumPy · Plotly · Streamlit")

w = workforce[workforce.department.isin(dept)]
c = complaints[complaints.department.isin(dept)]
h = hires[hires.year.isin(years)].copy()
corr = w.experience_years.corr(w.performance_score) if len(w) > 1 else np.nan
m1, m2, m3, m4 = st.columns(4)
m1.metric("Workforce records", f"{len(w):,}")
m2.metric("Departments", w.department.nunique())
m3.metric("Experience–performance r", f"{corr:.2f}" if pd.notna(corr) else "—")
m4.metric("Complaints (separate dataset)", int(c.complaints.sum()))

t1,t2,t3,t4,t5 = st.tabs(["Workforce", "Complaints & Privacy", "Recruitment", "Satisfaction", "Data Quality"])
with t1:
    st.subheader("Workforce & Performance")
    if w.empty:
        st.info("Select at least one department to explore workforce data.")
    else:
        a,b = st.columns(2)
        avg = w.groupby("department", as_index=False).performance_score.mean().sort_values("performance_score")
        with a:
            fig = px.bar(avg, x="performance_score", y="department", orientation="h", color="department", color_discrete_map=PALETTE, text_auto=".2f", title="Average Performance by Department")
            fig.update_layout(showlegend=False); fig.update_xaxes(range=[0,5.5], title="Average score (1–5)"); fig.update_yaxes(title=None)
            show(fig,"performance")
        with b:
            fig=px.box(w,x="department",y="experience_years",color="department",color_discrete_map=PALETTE,title="Experience Distribution")
            fig.update_layout(showlegend=False); fig.update_yaxes(title="Years"); fig.update_xaxes(title=None)
            show(fig,"experience")
        points = w.groupby(["department","experience_years","performance_score"],as_index=False).size()
        fig=px.scatter(points,x="experience_years",y="performance_score",size="size",color="department",color_discrete_map=PALETTE,title="Experience vs Performance",labels={"size":"Employees","experience_years":"Years of experience","performance_score":"Performance score"},size_max=19)
        fig.update_yaxes(range=[0.5,5.5],dtick=1)
        show(fig,"correlation")
        st.info("The relationship is partly built into the synthetic data generation process; correlation does not establish causation.")
with t2:
    st.subheader("Employee Complaints & Responsible Reporting")
    if c.empty:
        st.info("Select at least one department to see complaint comparisons.")
    else:
        a,b=st.columns(2)
        for column,metric,title,key in [(a,"complaints","Complaint Counts","counts"),(b,"rate","Complaints per 100 Employees","rates")]:
            with column:
                fig=px.bar(c.sort_values(metric),x=metric,y="department",orientation="h",color="department",color_discrete_map=PALETTE,text_auto=".1f" if metric=="rate" else True,title=title)
                fig.update_layout(showlegend=False);fig.update_yaxes(title=None);fig.update_xaxes(title=title)
                show(fig,key)
        st.caption("Complaint rates count incidents per 100 employees, not the percentage of employees who complained. Repeated complaints are possible.")
    st.markdown("#### Privacy demonstration · IT (independent of the filter)")
    st.dataframe(privacy.round(1),hide_index=True,use_container_width=True)
    st.caption("Groups of 10 or fewer employees have counts and rates withheld in this example. This is basic suppression on synthetic data, not a full privacy solution; totals may allow reconstruction.")
with t3:
    st.subheader("Recruitment Trends · 2023–2025")
    if h.empty:
        st.info("Select at least one recruitment year.")
    else:
        a,b=st.columns(2);a.metric("New hires in selected years",int(h.new_hires.sum()));b.metric("Months >10% above baseline",int((h.excess>10).sum()))
        fig=px.line(h,x="month_name",y="new_hires",color=h.year.astype(str),markers=True,color_discrete_map={"2023":"#B39DDB","2024":"#9575CD","2025":"#673AB7"},category_orders={"month_name":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]},title="Monthly Hiring by Year",labels={"color":"Year","month_name":"Month","new_hires":"New hires"})
        show(fig,"monthly")
        fig=go.Figure();fig.add_trace(go.Scatter(x=h.date,y=h.new_hires,name="Actual",mode="lines+markers",line=dict(color=PURPLE)));fig.add_trace(go.Scatter(x=h.date,y=h.baseline,name="Expected",mode="lines+markers",line=dict(color="#C66A9B",dash="dash")))
        high=h[h.excess>10];fig.add_trace(go.Scatter(x=high.date,y=high.new_hires,mode="markers",name="Above baseline >10%",marker=dict(color="#673AB7",size=11),text=high.excess.round(1),hovertemplate="%{x|%b %Y}: +%{text}%<extra></extra>"));fig.update_layout(title="Actual vs Expected Hiring",yaxis_title="New hires")
        show(fig,"actual")
        annual=h.groupby("year",as_index=False).new_hires.sum();annual["cumulative"]=annual.new_hires.cumsum();annual["year"]=annual.year.astype(str)
        fig=px.bar(annual,x="year",y="new_hires",text_auto=True,title="Annual New Hires",color_discrete_sequence=[PURPLE]);show(fig,"annual")
        fig=px.line(annual,x="year",y="cumulative",markers=True,title="Cumulative Hires in Selected Years",color_discrete_sequence=["#673AB7"]);show(fig,"cumulative")
        st.caption("Expected hiring uses the notebook's assumed 6.9% annual growth. Cumulative totals include only selected years.")
with t4:
    st.subheader("Employee Satisfaction · Simpson's Paradox")
    v1,v2=weighted(scores,"2024"),weighted(scores,"2025")
    a,b=st.columns(2);a.metric("Overall satisfaction · 2024",f"{v1:.2f} / 5");b.metric("Overall satisfaction · 2025",f"{v2:.2f} / 5",delta=f"{v2-v1:+.2f} points")
    compare=pd.concat([scores[["department","2024","2025"]],pd.DataFrame({"department":["Overall"],"2024":[v1],"2025":[v2]})],ignore_index=True).melt(id_vars="department",var_name="Year",value_name="Score")
    fig=px.bar(compare,x="department",y="Score",color="Year",barmode="group",text_auto=".2f",color_discrete_map={"2024":"#B39DDB","2025":"#673AB7"},title="Department vs Overall Satisfaction")
    fig.update_yaxes(range=[0,5.5]);show(fig,"satisfaction")
    mix=scores.melt(id_vars="department",value_vars=["employees_2024","employees_2025"],var_name="Year",value_name="Employees");mix["Year"]=mix.Year.str[-4:]
    fig=px.bar(mix,x="Year",y="Employees",color="department",color_discrete_map=PALETTE,title="Changing Workforce Composition");show(fig,"composition")
    st.info("Every department improves by 0.1 points, yet the weighted overall score falls because the workforce shifts toward departments with lower scores. This is Simpson's Paradox.")
with t5:
    st.subheader("Data Quality · Small Teaching Dataset")
    a,b,c3=st.columns(3);a.metric("Raw records",len(raw));b.metric("Duplicate records",int(raw.duplicated().sum()));c3.metric("Missing satisfaction",int(clean.satisfaction.isna().sum()))
    comparison=pd.DataFrame({"Stage":["Before cleaning","After excluding invalid value"],"Average experience":[clean.experience_years.mean(),clean.loc[clean.experience_years!=99,"experience_years"].mean()]})
    fig=px.bar(comparison,x="Stage",y="Average experience",text_auto=".1f",color="Stage",color_discrete_sequence=[PURPLE,"#D8A7C7"],title="Impact of an Invalid Experience Value")
    fig.update_layout(showlegend=False);fig.update_yaxes(title="Years");show(fig,"cleaning")
    st.caption("Comparison is after duplicate removal. Department alias Fin is standardized to Finance. Missing satisfaction is intentionally retained for analysis.")
    st.dataframe(clean,hide_index=True,use_container_width=True)
st.divider()
st.markdown("**Njood Alsaeed** · HR Analytics Portfolio | All datasets are synthetic and intended for educational purposes.")
