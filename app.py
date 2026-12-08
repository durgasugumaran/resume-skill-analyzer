import os
import streamlit as st
import PyPDF2
import re
import plotly.graph_objects as go
from datetime import datetime

# ---------- AUTO-CREATE STREAMLIT LIGHT THEME CONFIG ----------
os.makedirs(".streamlit", exist_ok=True)
config_path = os.path.join(".streamlit", "config.toml")
config_content = """[theme]
base="light"
primaryColor="#4f46e5"
backgroundColor="#f8fafc"
secondaryBackgroundColor="#ffffff"
textColor="#0f172a"
font="sans serif"
"""
if not os.path.exists(config_path) or open(config_path).read().strip() != config_content.strip():
    with open(config_path, "w") as f:
        f.write(config_content)

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="SkillPulse AI | Resume & ATS Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- CLEAN SAAS CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

.stApp {
    background: linear-gradient(180deg, #eef2ff 0%, #f8fafc 30%, #f1f5f9 100%) !important;
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1240px;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {background: transparent !important;}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #0f172a !important;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #f8fafc !important;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] span {
    color: #ffffff !important;
    font-weight: 600 !important;
}
.hero-banner, .hero-banner * {
    color: #ffffff !important;
}
/* KPI Cards */
.kpi-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(15, 23, 42, 0.04);
    transition: transform 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-4px);
    border-color: #6366f1;
}
.kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}
.kpi-title {
    color: #64748b;
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.kpi-icon-box {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.kpi-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 34px;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.1;
}
.kpi-sub {
    font-size: 12.5px;
    color: #64748b;
    margin-top: 6px;
}

/* Skill Badges */
.pill-matched {
    display: inline-flex;
    align-items: center;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 7px 14px;
    border-radius: 999px;
    margin: 4px;
    font-size: 13.5px;
    font-weight: 600;
}
.pill-missing {
    display: inline-flex;
    align-items: center;
    background: #fef2f2;
    color: #991b1b;
    border: 1px solid #fecaca;
    padding: 7px 14px;
    border-radius: 999px;
    margin: 4px;
    font-size: 13.5px;
    font-weight: 600;
}

/* ATS Rows */
.ats-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-bottom: 8px;
}
.ats-status-pass {
    background: #dcfce7;
    color: #166534;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
}
.ats-status-fail {
    background: #fee2e2;
    color: #991b1b;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
}

/* Roadmap & Comparison Cards */
.roadmap-card {
    background: #ffffff;
    border-left: 4px solid #4f46e5;
    border-top: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    padding: 16px 20px;
    border-radius: 12px;
    margin-bottom: 12px;
}
.glass-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.04);
    margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)

# ---------- SVG LOGOS & ICONS ----------
BRAND_LOGO_SVG = '<svg width="42" height="42" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="48" height="48" rx="14" fill="url(#logo_grad)"/><path d="M15 25L21 31L33 17" stroke="white" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="34" cy="32" r="4" fill="#38BDF8"/><defs><linearGradient id="logo_grad" x1="0" y1="0" x2="48" y2="48" gradientUnits="userSpaceOnUse"><stop stop-color="#6366F1"/><stop offset="1" stop-color="#EC4899"/></linearGradient></defs></svg>'

ICON_TARGET = '<svg width="20" height="20" fill="none" stroke="#4f46e5" stroke-width="2.2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>'
ICON_SHIELD = '<svg width="20" height="20" fill="none" stroke="#059669" stroke-width="2.2" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>'
ICON_LAYERS = '<svg width="20" height="20" fill="none" stroke="#d97706" stroke-width="2.2" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>'
ICON_SPARK = '<svg width="20" height="20" fill="none" stroke="#db2777" stroke-width="2.2" viewBox="0 0 24 24"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>'

# ---------- SKILL DATABASE & ROLES ----------
skills_db = {
    "Languages & Core": ["Python", "Java", "C++", "C", "JavaScript", "TypeScript", "SQL"],
    "Frontend & Web": ["HTML", "CSS", "React", "Angular", "Next.js", "Tailwind"],
    "Backend & APIs": ["Node.js", "Flask", "Django", "FastAPI", "REST API", "GraphQL"],
    "Data & AI": ["MySQL", "PostgreSQL", "MongoDB", "Machine Learning", "Deep Learning", "Data Science", "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Excel", "Power BI", "Tableau", "NLP"],
    "DevOps & Cloud": ["Git", "GitHub", "Docker", "Kubernetes", "AWS", "Azure", "Linux"],
    "Professional Skills": ["Communication", "Teamwork", "Problem Solving", "Leadership", "Agile"]
}

all_skills = [skill for category in skills_db.values() for skill in category]

job_roles = {
    "Python Backend Developer": ["Python", "SQL", "Django", "Flask", "REST API", "Git", "Docker"],
    "Full Stack Web Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js", "SQL", "Git"],
    "Data Analyst": ["Python", "SQL", "Excel", "Power BI", "Pandas", "NumPy", "Communication"],
    "AI / Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning", "Pandas", "NumPy", "TensorFlow", "SQL"]
}

recommendations = {
    "Python": "Build CLI automation tools and solve 50+ data structure problems on LeetCode.",
    "Django": "Architect a full-stack e-commerce or SaaS backend with Django REST Framework & JWT auth.",
    "Flask": "Develop lightweight microservices and deploy them on Render or AWS.",
    "SQL": "Master complex JOINs, CTEs, indexing, and window functions using PostgreSQL or MySQL.",
    "React": "Build responsive single-page apps using React Hooks, Context API, and Tailwind CSS.",
    "Power BI": "Create executive KPI dashboards using DAX formulas and automated data pipelines.",
    "Machine Learning": "Train and evaluate end-to-end classification & regression pipelines with Scikit-learn.",
    "Git": "Practice feature-branch workflows, pull requests, and maintain clean GitHub repositories.",
    "Docker": "Write multi-stage Dockerfiles to containerize your backend and database services.",
    "REST API": "Design clean RESTful endpoints with proper HTTP status codes and Swagger documentation."
}

# ---------- HELPER FUNCTIONS ----------
def extract_text_from_pdf(uploaded_file):
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text

def extract_skills(text):
    found = []
    for skill in all_skills:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return list(set(found))

def check_ats_health(text):
    checks = {
        "Professional Email": bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)),
        "Contact Phone Number": bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)),
        "LinkedIn / GitHub Profile": bool(re.search(r"(linkedin\.com|github\.com)", text, re.IGNORECASE)),
        "Academic / Education Details": bool(re.search(r"\b(education|academic|university|college|b\.tech|b\.e|b\.sc|mca|degree)\b", text, re.IGNORECASE)),
        "Hands-on Projects Section": bool(re.search(r"\b(projects|personal projects|academic projects)\b", text, re.IGNORECASE)),
        "Work Experience / Internships": bool(re.search(r"\b(experience|internship|work history|employment)\b", text, re.IGNORECASE))
    }
    score = int((sum(checks.values()) / len(checks)) * 100)
    return checks, score

def create_gauge_chart(score, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={'suffix': "%", 'font': {'size': 36, 'family': 'Plus Jakarta Sans', 'color': '#0f172a'}},
        title={'text': title, 'font': {'size': 15, 'family': 'Plus Jakarta Sans', 'color': '#0f172a'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8", 'tickfont': {'color': '#334155'}},
            'bar': {'color': color, 'thickness': 0.28},
            'bgcolor': "#f1f5f9",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 50], 'color': '#fef2f2'},
                {'range': [50, 80], 'color': '#fffbeb'},
                {'range': [80, 100], 'color': '#ecfdf5'}
            ],
        }
    ))
    fig.update_layout(
        template="plotly_white",
        height=240,
        margin=dict(t=45, b=15, l=25, r=25),
        paper_bgcolor='#ffffff',
        font={'family': 'Inter', 'color': '#0f172a'}
    )
    return fig

def create_category_bar_chart(found_skills):
    categories = []
    counts = []
    for cat, skills in skills_db.items():
        c = len([s for s in skills if s in found_skills])
        if c > 0:
            categories.append(cat)
            counts.append(c)

    fig = go.Figure(go.Bar(
        x=counts,
        y=categories,
        orientation='h',
        marker=dict(color='#4f46e5', cornerradius=8),
        text=counts,
        textposition='auto',
        textfont=dict(color='#ffffff', size=13, family='Plus Jakarta Sans')
    ))
    fig.update_layout(
        template="plotly_white",
        title={'text': "Detected Skills by Domain", 'font': {'size': 15, 'family': 'Plus Jakarta Sans', 'color': '#0f172a'}},
        height=250,
        margin=dict(t=45, b=20, l=10, r=20),
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff',
        xaxis=dict(
            showgrid=True,
            gridcolor='#e2e8f0',
            zeroline=False,
            tickfont=dict(color='#0f172a', size=12)
        ),
        yaxis=dict(
            autorange="reversed",
            tickfont=dict(color='#0f172a', size=13, family='Inter')
        )
    )
    return fig

def generate_report_text(role, match_score, ats_score, found, matched, missing):
    report = f"""====================================================
SKILLPULSE AI - RESUME & ATS DIAGNOSTIC REPORT
Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}
====================================================

Target Role: {role}
Role Match Score: {match_score:.1f}%
ATS Compatibility Score: {ats_score}%

[1] MATCHED SKILLS ({len(matched)})
{', '.join(matched) if matched else 'None'}

[2] SKILL GAPS TO BRIDGE ({len(missing)})
{', '.join(missing) if missing else 'None'}

[3] ALL DETECTED SKILLS ({len(found)})
{', '.join(found) if found else 'None'}

[4] PERSONALIZED LEARNING ROADMAP
"""
    for skill in missing:
        rec = recommendations.get(skill, f"Master {skill} fundamentals and build a portfolio project.")
        report += f"• {skill}: {rec}\n"
    return report

# ---------- SIDEBAR NAVIGATION ----------
with st.sidebar:
    st.markdown(f'<div style="display:flex; align-items:center; gap:12px; padding:10px 0 20px 0;">{BRAND_LOGO_SVG}<div><div style="font-family:\'Plus Jakarta Sans\'; font-weight:800; font-size:20px; color:#ffffff;">SkillPulse AI</div><div style="font-size:12px; color:#94a3b8;">Talent & ATS Intelligence</div></div></div>', unsafe_allow_html=True)

    st.markdown('<div style="font-size:11px; font-weight:700; color:#94a3b8; letter-spacing:0.08em; margin-bottom:6px;">SELECT WORKSPACE</div>', unsafe_allow_html=True)
    app_mode = st.selectbox(
        "Workspace Mode",
        ["Resume Diagnostic Studio", "Candidate Comparison Arena"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown('<div style="background:#1e293b; padding:16px; border-radius:14px; border:1px solid #334155;"><div style="font-weight:700; font-size:13px; color:#818cf8; margin-bottom:6px;">PRO TIP FOR CANDIDATES</div><div style="font-size:12.5px; color:#cbd5e1; line-height:1.5;">Ensure your PDF uses selectable text (not scanned images) and includes direct links to your GitHub & LinkedIn profiles.</div></div>', unsafe_allow_html=True)

# ---------- HERO HEADER ----------
st.markdown(f'''
<div class="hero-banner" style="background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%); padding: 32px 38px; border-radius: 22px; margin-bottom: 28px; box-shadow: 0 20px 40px -15px rgba(30, 27, 75, 0.35);">
    <div style="display:flex; align-items:center; gap:14px; margin-bottom:14px;">
        {BRAND_LOGO_SVG}
        <span style="background:rgba(99,102,241,0.35); border:1px solid rgba(129,140,248,0.6); padding:5px 14px; border-radius:999px; font-size:12px; font-weight:700; letter-spacing:0.05em;">AI-POWERED ATS ENGINE V2.0</span>
    </div>
    <span style="display:block; font-family:'Plus Jakarta Sans', sans-serif; font-size:34px; font-weight:800; line-height:1.2;">Resume Skill & ATS Intelligence</span>
    <span style="display:block; opacity:0.9; font-size:15.5px; margin-top:10px; max-width:700px; line-height:1.5;">Benchmark your resume against industry roles or live Job Descriptions. Identify skill gaps, validate ATS parsing readiness, and generate an actionable upskilling roadmap.</span>
</div>
''', unsafe_allow_html=True)

# =========================================================
# WORKSPACE 1: RESUME DIAGNOSTIC STUDIO
# =========================================================
if app_mode == "Resume Diagnostic Studio":
    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown('<div style="font-family:\'Plus Jakarta Sans\'; font-size:18px; font-weight:700; color:#0f172a; margin-bottom:8px;">1. Upload Candidate Resume</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Drop your PDF resume here", type=["pdf"])

    with col2:
        st.markdown('<div style="font-family:\'Plus Jakarta Sans\'; font-size:18px; font-weight:700; color:#0f172a; margin-bottom:8px;">2. Select Target Benchmark</div>', unsafe_allow_html=True)
        match_mode = st.radio("Benchmark Source:", ["Industry Role Preset", "Custom Job Description (JD)"], horizontal=True)

        if match_mode == "Industry Role Preset":
            selected_role = st.selectbox("Choose Target Role", list(job_roles.keys()))
            custom_jd = ""
        else:
            selected_role = "Custom Job Description"
            custom_jd = st.text_area("Paste Job Description (JD)", height=105, placeholder="Paste full job requirements here to extract target skills...")

    if uploaded_file is not None:
        resume_text = extract_text_from_pdf(uploaded_file)

        if not resume_text.strip():
            st.error("Unable to parse text from this PDF. Please upload a standard text-based PDF document.")
            st.stop()

        if match_mode == "Industry Role Preset":
            required_skills = job_roles[selected_role]
        else:
            if not custom_jd.strip():
                st.warning("Paste a Job Description above to run the custom benchmark.")
                st.stop()
            required_skills = extract_skills(custom_jd)
            if not required_skills:
                st.warning("No recognizable technical skills detected in the pasted JD. Try including more specific role requirements.")
                st.stop()

        # Perform Core Analytics
        found_skills = extract_skills(resume_text)
        matched_skills = [s for s in required_skills if s in found_skills]
        missing_skills = [s for s in required_skills if s not in found_skills]
        match_score = (len(matched_skills) / len(required_skills)) * 100
        ats_checks, ats_score = check_ats_health(resume_text)

        st.markdown("<br>", unsafe_allow_html=True)

        # Top 4 SaaS KPI Cards
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span class="kpi-title">Role Match</span><div class="kpi-icon-box" style="background:#eef2ff;">{ICON_TARGET}</div></div><div class="kpi-value">{match_score:.0f}%</div><div class="kpi-sub">Alignment with target role</div></div>', unsafe_allow_html=True)

        with k2:
            st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span class="kpi-title">ATS Health</span><div class="kpi-icon-box" style="background:#ecfdf5;">{ICON_SHIELD}</div></div><div class="kpi-value">{ats_score}%</div><div class="kpi-sub">Structure & contact readiness</div></div>', unsafe_allow_html=True)

        with k3:
            st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span class="kpi-title">Matched Skills</span><div class="kpi-icon-box" style="background:#fffbeb;">{ICON_LAYERS}</div></div><div class="kpi-value">{len(matched_skills)} <span style="font-size:18px; color:#94a3b8;">/ {len(required_skills)}</span></div><div class="kpi-sub">Core requirements met</div></div>', unsafe_allow_html=True)

        with k4:
            st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span class="kpi-title">Total Skills</span><div class="kpi-icon-box" style="background:#fdf2f8;">{ICON_SPARK}</div></div><div class="kpi-value">{len(found_skills)}</div><div class="kpi-sub">Across all tech domains</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Clean Tabbed Workspace
        tab1, tab2, tab3, tab4 = st.tabs([
            "Visual Analytics",
            "Skill Gap & Roadmap",
            "ATS Diagnostics",
            "Extracted Text"
        ])

        with tab1:
            g1, g2, g3 = st.columns([1, 1, 1.3])
            with g1:
                st.plotly_chart(create_gauge_chart(match_score, "Skill Match Index", "#4f46e5"), use_container_width=True, config={'displayModeBar': False})
            with g2:
                st.plotly_chart(create_gauge_chart(ats_score, "ATS Readiness Index", "#10b981"), use_container_width=True, config={'displayModeBar': False})
            with g3:
                if found_skills:
                    st.plotly_chart(create_category_bar_chart(found_skills), use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("No categorized skills found to plot.")

        with tab2:
            sc1, sc2 = st.columns(2, gap="large")
            with sc1:
                st.markdown("#### Matched Core Skills")
                if matched_skills:
                    pills = "".join(f'<span class="pill-matched">✓ {s}</span>' for s in matched_skills)
                    st.markdown(pills, unsafe_allow_html=True)
                else:
                    st.info("No target skills matched yet.")

            with sc2:
                st.markdown("#### Missing Skills (Action Required)")
                if missing_skills:
                    pills = "".join(f'<span class="pill-missing">✕ {s}</span>' for s in missing_skills)
                    st.markdown(pills, unsafe_allow_html=True)
                else:
                    st.success("All target role skills are present on your resume!")

            st.markdown("---")
            st.markdown("#### Personalized Upskilling Roadmap")
            if missing_skills:
                for skill in missing_skills:
                    tip = recommendations.get(skill, f"Complete a structured hands-on project demonstrating {skill} proficiency.")
                    st.markdown(f'<div class="roadmap-card"><div style="font-weight:700; color:#1e1b4b; font-size:15px; margin-bottom:4px;">Acquire: {skill}</div><div style="color:#475569; font-size:14px;">{tip}</div></div>', unsafe_allow_html=True)
            else:
                st.success("Your profile meets 100% of the skill requirements. Focus on quantifying your project impact with metrics!")

        with tab3:
            st.markdown("#### Automated ATS Section & Metadata Audit")
            ac1, ac2 = st.columns(2)
            items = list(ats_checks.items())
            for idx, (label, passed) in enumerate(items):
                target_col = ac1 if idx % 2 == 0 else ac2
                badge = '<span class="ats-status-pass">VERIFIED</span>' if passed else '<span class="ats-status-fail">MISSING</span>'
                with target_col:
                    st.markdown(f'<div class="ats-row"><span style="font-weight:600; color:#1e293b; font-size:14px;">{label}</span>{badge}</div>', unsafe_allow_html=True)

        with tab4:
            st.text_area("Parsed PDF Content", resume_text, height=280)

        # Bottom Export Bar
        st.markdown("---")
        exp1, exp2 = st.columns([3, 1])
        with exp1:
            st.caption("Export a comprehensive plain-text diagnostic summary for your career portfolio or mentor review.")
        with exp2:
            report_txt = generate_report_text(selected_role, match_score, ats_score, found_skills, matched_skills, missing_skills)
            st.download_button(
                label="Download Diagnostic Report",
                data=report_txt,
                file_name="SkillPulse_Diagnostic_Report.txt",
                mime="text/plain",
                use_container_width=True
            )

    else:
        st.markdown('<div style="text-align:center; padding: 48px 20px; background:white; border-radius:18px; border:1px dashed #cbd5e1; margin-top:16px;"><div style="font-size:18px; font-weight:700; color:#1e293b; margin-bottom:6px;">Ready to Analyse Your Profile</div><div style="font-size:14px; color:#64748b;">Upload a PDF resume above to unlock visual gauges, ATS diagnostics, and skill gap insights.</div></div>', unsafe_allow_html=True)

# =========================================================
# WORKSPACE 2: CANDIDATE COMPARISON ARENA
# =========================================================
elif app_mode == "Candidate Comparison Arena":
    st.markdown('<div style="font-family:\'Plus Jakarta Sans\'; font-size:18px; font-weight:700; color:#0f172a; margin-bottom:8px;">Side-by-Side Candidate Benchmarking</div>', unsafe_allow_html=True)
    target_role = st.selectbox("Select Role Benchmark", list(job_roles.keys()))
    req_skills = job_roles[target_role]

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        file_a = st.file_uploader("Upload Candidate A (PDF)", type=["pdf"], key="res_a")
    with col_b:
        file_b = st.file_uploader("Upload Candidate B (PDF)", type=["pdf"], key="res_b")

    if file_a and file_b:
        text_a = extract_text_from_pdf(file_a)
        text_b = extract_text_from_pdf(file_b)

        skills_a = extract_skills(text_a)
        skills_b = extract_skills(text_b)

        match_a = [s for s in req_skills if s in skills_a]
        match_b = [s for s in req_skills if s in skills_b]

        score_a = (len(match_a) / len(req_skills)) * 100
        score_b = (len(match_b) / len(req_skills)) * 100

        _, ats_a = check_ats_health(text_a)
        _, ats_b = check_ats_health(text_b)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")

        pills_a = "".join(f'<span class="pill-matched">✓ {s}</span>' for s in match_a) if match_a else '<span style="color:#94a3b8;">None</span>'
        pills_b = "".join(f'<span class="pill-matched">✓ {s}</span>' for s in match_b) if match_b else '<span style="color:#94a3b8;">None</span>'

        with c1:
            st.markdown(f'<div class="glass-card"><h3 style="margin-top:0; color:#1e1b4b;">Candidate A</h3><div style="display:flex; gap:20px; margin:16px 0;"><div><span style="font-size:12px; color:#64748b; font-weight:700;">ROLE MATCH</span><div style="font-size:28px; font-weight:800; color:#4f46e5;">{score_a:.0f}%</div></div><div><span style="font-size:12px; color:#64748b; font-weight:700;">ATS SCORE</span><div style="font-size:28px; font-weight:800; color:#10b981;">{ats_a}%</div></div></div><div style="font-size:13px; font-weight:600; color:#475569; margin-bottom:8px;">Matched Skills:</div>{pills_a}</div>', unsafe_allow_html=True)

        with c2:
            st.markdown(f'<div class="glass-card"><h3 style="margin-top:0; color:#1e1b4b;">Candidate B</h3><div style="display:flex; gap:20px; margin:16px 0;"><div><span style="font-size:12px; color:#64748b; font-weight:700;">ROLE MATCH</span><div style="font-size:28px; font-weight:800; color:#4f46e5;">{score_b:.0f}%</div></div><div><span style="font-size:12px; color:#64748b; font-weight:700;">ATS SCORE</span><div style="font-size:28px; font-weight:800; color:#10b981;">{ats_b}%</div></div></div><div style="font-size:13px; font-weight:600; color:#475569; margin-bottom:8px;">Matched Skills:</div>{pills_b}</div>', unsafe_allow_html=True)

        if score_a > score_b:
            st.success(f"Recommended Shortlist: Candidate A leads by +{score_a - score_b:.1f}% skill alignment for {target_role}.")
        elif score_b > score_a:
            st.success(f"Recommended Shortlist: Candidate B leads by +{score_b - score_a:.1f}% skill alignment for {target_role}.")
        else:
            st.info("Tie Score: Both candidates demonstrate equal skill coverage. Compare ATS scores and project depth.")