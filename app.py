import math
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Kuwait Cyber Scam Analytics | 2026", page_icon="🛡️", layout="wide")

# Palette
BG, PANEL = "#07111F", "#101E30"
CYAN, BLUE, PURPLE, PINK, GREEN, AMBER = "#29D3E8", "#5687FF", "#A78BFA", "#F472B6", "#35D39A", "#F5B84B"
TEXT, MUTED = "#EAF2FF", "#9FB1C8"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp {{background:radial-gradient(circle at 8% 0%,rgba(41,211,232,.13),transparent 27%),radial-gradient(circle at 95% 8%,rgba(167,139,250,.13),transparent 25%),linear-gradient(135deg,#06101D,#0A1728 55%,#091323);color:{TEXT};font-family:'DM Sans',sans-serif}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,#0D1B2C,#091523);border-right:1px solid #26384B}}
h1,h2,h3 {{font-family:'Space Grotesk',sans-serif!important;color:{TEXT}!important}}
.hero {{padding:28px 30px;border-radius:22px;background:linear-gradient(115deg,#14263B,#0C1D30);border:1px solid rgba(41,211,232,.25);box-shadow:0 18px 55px #0005;margin-bottom:20px}}
.eyebrow {{color:{CYAN};letter-spacing:2.4px;font-size:11px;font-weight:800}}
.hero-title {{font-family:'Space Grotesk';font-size:clamp(28px,3.4vw,44px);line-height:1.1;font-weight:700;margin:10px 0;color:{TEXT}}}
.hero-sub {{color:{MUTED};font-size:14px;max-width:780px}}
.tag {{display:inline-block;border:1px solid #29D3E84A;background:#29D3E812;color:{CYAN};padding:6px 11px;border-radius:99px;font-size:11px;font-weight:700;margin:5px 5px 0 0}}
.kpi {{background:linear-gradient(145deg,#14263B,#0D1C2D);border:1px solid #94A3B824;border-radius:17px;padding:17px 18px;min-height:112px;box-shadow:0 10px 28px #0003}}
.kpi-label {{color:{MUTED};font-size:11px;font-weight:700;letter-spacing:.6px}}
.kpi-value {{color:{TEXT};font-family:'Space Grotesk';font-size:29px;font-weight:700;margin-top:7px}}
.kpi-note {{font-size:11px;margin-top:3px}}
.section {{color:{CYAN};font-size:11px;letter-spacing:1.7px;font-weight:800;text-transform:uppercase;margin:8px 0 13px}}
.insight,.source-card {{border:1px solid #94A3B824;background:#101E30E8;padding:15px 17px;border-radius:15px;margin-bottom:9px}}
.insight-title {{font-weight:700;color:{TEXT};margin-bottom:5px}}
.insight-body,.footnote {{color:{MUTED};font-size:12px;line-height:1.55}}
.source-card a {{color:{CYAN};text-decoration:none;font-weight:700}}
div[data-testid="stMetric"] {{background:#101E30;border:1px solid #94A3B822;padding:13px 15px;border-radius:14px}}
div[data-testid="stMetricLabel"] {{color:{MUTED}}}
div[data-testid="stMetricValue"] {{color:{TEXT}}}
.stTabs [data-baseweb="tab"] {{background:#101E30;border-radius:10px 10px 0 0;padding:10px 16px}}
.stTabs [aria-selected="true"] {{background:#29D3E822!important;color:{CYAN}!important}}
.stButton button,.stDownloadButton button {{border-radius:10px;background:linear-gradient(90deg,#137E91,#3158A8);color:white;border:1px solid #29D3E855;font-weight:700}}
</style>
""", unsafe_allow_html=True)

# Dataset: published aggregate counts; June channel split unavailable
monthly = pd.DataFrame({"Month":["April","May","June","July"],"Scam_Reports":[172,250,70,156]})
channels = pd.DataFrame({
    "Channel":["Websites","WhatsApp","Social Media","Phone Calls","SMS"],
    "April":[87,34,31,18,2],"May":[128,24,63,32,3],"July":[54,26,24,52,np.nan]
})
month_order = ["April","May","June","July"]
colors = [CYAN,BLUE,PURPLE,PINK,AMBER]
channel_totals = channels.set_index("Channel")[["April","May","July"]].sum(axis=1)
monthly_total = int(monthly.Scam_Reports.sum())
channel_total = int(channel_totals.sum())
mean = monthly.Scam_Reports.mean()
median = monthly.Scam_Reports.median()
variance = monthly.Scam_Reports.var(ddof=0)
std = monthly.Scam_Reports.std(ddof=0)
website = int(channel_totals["Websites"])
whatsapp = int(channel_totals["WhatsApp"])
p = website/channel_total
conditional = website/(website+whatsapp)
binom = math.comb(5,3)*p**3*(1-p)**2
z = 1.96
den = 1+z*z/channel_total
center = (p+z*z/(2*channel_total))/den
half = z*math.sqrt(p*(1-p)/channel_total+z*z/(4*channel_total**2))/den
ci_low, ci_high = center-half, center+half

def kpi(label,value,note,color=CYAN):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note" style="color:{color}">{note}</div></div>',unsafe_allow_html=True)

def chart_style(fig,height=360):
    fig.update_layout(template="plotly_dark",height=height,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans",color=TEXT),margin=dict(l=12,r=12,t=50,b=12),
        title=dict(font=dict(size=16,color=TEXT),x=.02),legend=dict(bgcolor="rgba(0,0,0,0)",orientation="h",y=-.22),
        xaxis=dict(gridcolor="rgba(148,163,184,.10)"),yaxis=dict(gridcolor="rgba(148,163,184,.10)"))
    return fig

with st.sidebar:
    st.markdown("## 🛡️ CYBER INSIGHTS")
    st.caption("KUWAIT • 2026")
    page = st.radio("Explore dashboard",["Overview","Monthly Trends","Channel Analysis","Statistics & Probability","Dataset & Sources"])
    st.markdown("---")
    st.markdown("**Project scope**")
    st.caption("Publicly reported CITRA-attributed scam-report figures")
    st.caption("April–July 2026")
    st.markdown("---")
    st.caption("Built with Python • Pandas • Plotly • Streamlit")
    st.caption("Independent educational portfolio project")

st.markdown(f"""
<div class="hero">
 <div class="eyebrow">CYBERSECURITY • STATISTICAL INTELLIGENCE</div>
 <div class="hero-title">Kuwait Cyber Scam<br>Reports Analytics <span style="color:{CYAN}">2026</span></div>
 <div class="hero-sub">An interactive statistical exploration of publicly reported scam complaints — uncovering monthly patterns, reported channels and probability-based insights.</div>
 <div style="margin-top:13px"><span class="tag">APR–JUL 2026</span><span class="tag">DESCRIPTIVE STATISTICS</span><span class="tag">PROBABILITY ANALYSIS</span><span class="tag">DATA VISUALIZATION</span></div>
</div>
""",unsafe_allow_html=True)

if page=="Overview":
    st.markdown('<div class="section">EXECUTIVE SNAPSHOT</div>',unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    with a:kpi("TOTAL MONTHLY REPORTS",f"{monthly_total:,}","Four reported months")
    with b:kpi("MONTHLY AVERAGE",f"{mean:.0f}","Reports per month",BLUE)
    with c:kpi("PEAK MONTH","May","250 reports",PURPLE)
    with d:kpi("CHANNEL-LABELLED RECORDS",f"{channel_total:,}","April, May and July only",GREEN)
    left,right=st.columns([1.25,1])
    with left:
        fig=px.bar(monthly,x="Month",y="Scam_Reports",text="Scam_Reports",color="Month",category_orders={"Month":month_order},
            color_discrete_sequence=[CYAN,BLUE,PURPLE,GREEN],title="Monthly scam reports")
        fig.update_traces(textposition="outside")
        fig.update_yaxes(title="Number of reports",rangemode="tozero")
        st.plotly_chart(chart_style(fig),use_container_width=True)
    with right:
        dist=channel_totals.rename("Reports").reset_index()
        fig=px.pie(dist,names="Channel",values="Reports",hole=.60,color="Channel",color_discrete_sequence=colors,title="Channel mix • labelled records")
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(chart_style(fig),use_container_width=True)
    st.markdown('<div class="section">KEY TAKEAWAYS</div>',unsafe_allow_html=True)
    x,y,q=st.columns(3)
    with x:st.markdown('<div class="insight"><div class="insight-title">📈 May was the peak month</div><div class="insight-body">250 reports were recorded in May, the highest monthly figure in this four-month dataset.</div></div>',unsafe_allow_html=True)
    with y:st.markdown(f'<div class="insight"><div class="insight-title">🌐 Websites led channel reports</div><div class="insight-body">Websites represent {p:.2%} of the 578 channel-labelled records available for April, May and July.</div></div>',unsafe_allow_html=True)
    with q:st.markdown('<div class="insight"><div class="insight-title">ℹ️ Coverage matters</div><div class="insight-body">June has a monthly total, but its channel breakdown is unavailable in the collected sources.</div></div>',unsafe_allow_html=True)

elif page=="Monthly Trends":
    st.markdown('<div class="section">TIME SERIES EXPLORATION</div>',unsafe_allow_html=True)
    chosen=st.multiselect("Choose months",month_order,default=month_order)
    view=monthly[monthly.Month.isin(chosen)]
    if view.empty:st.info("Select at least one month.")
    else:
        fig=go.Figure(go.Scatter(x=view.Month,y=view.Scam_Reports,mode="lines+markers+text",text=view.Scam_Reports,textposition="top center",
            line=dict(color=CYAN,width=4,shape="spline"),marker=dict(size=12,color=BLUE,line=dict(color=TEXT,width=2))))
        fig.update_layout(title="Monthly reporting trend",xaxis_title="",yaxis_title="Reports")
        st.plotly_chart(chart_style(fig,420),use_container_width=True)
        m1,m2,m3=st.columns(3)
        m1.metric("Selected total",f"{view.Scam_Reports.sum():,}")
        m2.metric("Selected average",f"{view.Scam_Reports.mean():.1f}")
        m3.metric("Highest selected month",view.loc[view.Scam_Reports.idxmax(),"Month"])
        st.dataframe(view,use_container_width=True,hide_index=True)
    st.info("Only four monthly observations are available. Do not interpret this short period as a long-term or seasonal trend.")

elif page=="Channel Analysis":
    st.markdown('<div class="section">REPORTED CHANNEL MIX</div>',unsafe_allow_html=True)
    st.caption("Channel-level data is available for April, May and July. June is excluded because its channel breakdown was not reported.")
    selected=st.multiselect("Choose channels",channels.Channel.tolist(),default=channels.Channel.tolist())
    subset=channels[channels.Channel.isin(selected)]
    left,right=st.columns([1.2,1])
    with left:
        long=subset.melt(id_vars="Channel",var_name="Month",value_name="Reports")
        fig=px.bar(long,x="Channel",y="Reports",color="Month",barmode="group",title="Channel reports by month",
            color_discrete_map={"April":CYAN,"May":BLUE,"July":PURPLE})
        fig.update_layout(xaxis_title="",yaxis_title="Reports")
        st.plotly_chart(chart_style(fig,390),use_container_width=True)
    with right:
        totals=subset.set_index("Channel")[["April","May","July"]].sum(axis=1).rename("Reports").reset_index()
        fig=px.pie(totals,names="Channel",values="Reports",hole=.55,title="Selected channel share",color="Channel",color_discrete_sequence=colors)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(chart_style(fig,390),use_container_width=True)
    st.subheader("Channel summary")
    totals["Share"]=totals.Reports/totals.Reports.sum()
    totals["Share"]=totals.Share.map(lambda v:f"{v:.2%}")
    st.dataframe(totals.sort_values("Reports",ascending=False),use_container_width=True,hide_index=True)
    st.caption("Blank July SMS means the source did not provide a separate SMS count; it is not treated as zero.")

elif page=="Statistics & Probability":
    st.markdown('<div class="section">DESCRIPTIVE STATISTICS</div>',unsafe_allow_html=True)
    mode="No mode" if monthly.Scam_Reports.nunique()==len(monthly) else str(monthly.Scam_Reports.mode().tolist())
    summary=pd.DataFrame({"Measure":["Total","Mean","Median","Mode","Minimum","Maximum","Range","Population variance","Population standard deviation"],
        "Result":[f"{monthly_total}",f"{mean:.2f}",f"{median:.2f}",mode,str(monthly.Scam_Reports.min()),str(monthly.Scam_Reports.max()),str(monthly.Scam_Reports.max()-monthly.Scam_Reports.min()),f"{variance:.2f}",f"{std:.2f}"]})
    st.dataframe(summary,use_container_width=True,hide_index=True)
    st.markdown('<div class="section">PROBABILITY ANALYSIS</div>',unsafe_allow_html=True)
    p1,p2,p3=st.columns(3)
    p1.metric("P(Website)",f"{p:.2%}",f"{website} / {channel_total} labelled records")
    p2.metric("P(Website | Website or WhatsApp)",f"{conditional:.2%}",f"{website} / {website+whatsapp}")
    p3.metric("Binomial P(X = 3), n = 5",f"{binom:.2%}","Using observed website proportion as p")
    st.subheader("95% Wilson confidence interval")
    c1,c2,c3=st.columns(3)
    c1.metric("Lower bound",f"{ci_low:.2%}")
    c2.metric("Observed share",f"{p:.2%}")
    c3.metric("Upper bound",f"{ci_high:.2%}")
    st.markdown(f'<div class="insight"><div class="insight-title">Interpretation & assumptions</div><div class="insight-body">The observed website share is {p:.2%} among {channel_total} channel-labelled records. The Wilson interval is an illustrative binomial-proportion interval. Public complaint records are not necessarily a random sample of all scam attempts or people in Kuwait. The binomial model assumes independent trials and constant probability.</div></div>',unsafe_allow_html=True)

else:
    st.markdown('<div class="section">DATA TRANSPARENCY & SOURCES</div>',unsafe_allow_html=True)
    st.write("This dashboard uses manually structured tables based on published aggregate complaint figures attributed to Kuwait's Communication and Information Technology Regulatory Authority (CITRA). It is not a raw incident-level dataset.")
    st.subheader("Monthly report counts")
    st.dataframe(monthly,use_container_width=True,hide_index=True)
    st.subheader("Channel breakdown")
    st.dataframe(channels,use_container_width=True,hide_index=True)
    st.subheader("Original reporting and reference sources")
    sources=[
        ("April 2026 — 172 reports and channel breakdown","Arab Times Online","https://www.arabtimesonline.com/news/kuwait-handled-172-cyber-scam-reports-in-april-websites-top-scam-list/"),
        ("May 2026 — 250 reports and channel breakdown","Arab Times Online","https://www.arabtimesonline.com/news/250-fraud-scam-cases-in-may-26/"),
        ("June total 70; July total 156 and July channel breakdown","Kuwait Times","https://kuwaittimes.com/article/47640/kuwait/other-news/citra-handled-156-scam-reports-in-july-mostly-links-calls/"),
        ("Official CITRA Reports and Data page","CITRA Kuwait","https://www.citra.gov.kw/sites/en/pages/reports.aspx"),
    ]
    for title,publisher,url in sources:
        st.markdown(f'<div class="source-card"><b>{title}</b><div class="footnote">{publisher} · <a href="{url}" target="_blank">Open source ↗</a></div></div>',unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:st.download_button("⬇️ Download monthly_data.csv",monthly.to_csv(index=False).encode(), "monthly_data.csv","text/csv")
    with c2:st.download_button("⬇️ Download channel_data.csv",channels.to_csv(index=False).encode(),"channel_data.csv","text/csv")
    st.warning("Coverage note: monthly total = 648 across April–July. Channel-labelled total = 578 across April, May and July only. June channel data is unavailable; July SMS is not separately reported. Missing values are left blank, not changed to zero.")
    st.caption("Independent educational portfolio project. Not affiliated with or endorsed by CITRA.")

st.markdown("---")
st.markdown('<div class="footnote">KUWAIT CYBER SCAM REPORTS ANALYTICS • 2026 &nbsp; | &nbsp; Educational statistical case study &nbsp; | &nbsp; Publicly reported aggregate complaint data</div>',unsafe_allow_html=True)
