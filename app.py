"""
app.py
------
AI Cover Letter Generator — Main Streamlit Application
Author: Mayank Jain
"""

import os
import sys
import json
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv

# ── Load env vars ─────────────────────────────────────────────────────────────
load_dotenv()

# ── Ensure modules are importable ─────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from modules.resume_parser       import parse_resume
from modules.jd_parser           import extract_jd_text, parse_jd
from modules.cover_letter_generator import (
    generate_cover_letter, improve_tone, suggest_improvements
)
from modules.ats_scoring         import compute_match_score, estimate_cover_letter_ats_score, keyword_gap_analysis
from modules.pdf_generator       import generate_pdf
from modules.word_generator      import generate_docx
from utils.helpers               import safe_filename, timestamp, score_color, check_api_keys


# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="AI Cover Letter Generator",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject global CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Lora:ital,wght@0,400;0,600;1,400&display=swap');

/* ── Root variables ── */
:root {
    --navy:   #0D1B2A;
    --blue:   #1B4F72;
    --gold:   #C9A84C;
    --light:  #F8FAFC;
    --gray:   #6B7280;
    --border: #E2E8F0;
    --green:  #059669;
    --amber:  #D97706;
    --red:    #DC2626;
    --card-bg:#FFFFFF;
    --radius: 12px;
}

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #F0F4F8 0%, #E8EEF5 100%);
}

/* ── Hide Streamlit branding ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--navy) !important;
    border-right: 3px solid var(--gold);
}
section[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stTextInput label,
section[data-testid="stSidebar"] .stCheckbox label {
    color: #94A3B8 !important;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* ── Cards ── */
.card {
    background: var(--card-bg);
    border-radius: var(--radius);
    padding: 1.5rem 1.75rem;
    border: 1px solid var(--border);
    box-shadow: 0 2px 8px rgba(13,27,42,0.06);
    margin-bottom: 1.25rem;
}

/* ── Section headers ── */
.section-header {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--gold);
    margin-bottom: 0.5rem;
    padding-bottom: 0.35rem;
    border-bottom: 2px solid var(--gold);
    display: inline-block;
}

/* ── App title ── */
.app-title {
    font-family: 'Lora', serif;
    font-size: 2rem;
    font-weight: 600;
    color: var(--navy);
    letter-spacing: -0.02em;
}
.app-subtitle {
    color: var(--gray);
    font-size: 0.95rem;
    font-weight: 400;
    margin-top: 0.25rem;
}

/* ── Score badge ── */
.score-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 64px;
    height: 64px;
    border-radius: 50%;
    font-size: 1.3rem;
    font-weight: 800;
    color: white;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

/* ── Cover letter output ── */
.cl-output {
    font-family: 'Lora', serif;
    font-size: 0.97rem;
    line-height: 1.8;
    color: #1A202C;
    background: white;
    padding: 2rem 2.5rem;
    border-radius: var(--radius);
    border: 1px solid var(--border);
    white-space: pre-wrap;
    box-shadow: 0 4px 20px rgba(13,27,42,0.08);
}

/* ── Keyword pill ── */
.kw-pill {
    display: inline-block;
    background: #EFF6FF;
    color: #1D4ED8;
    border: 1px solid #BFDBFE;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.78rem;
    margin: 2px;
    font-weight: 500;
}
.kw-pill.missing {
    background: #FEF2F2;
    color: #B91C1C;
    border-color: #FECACA;
}
.kw-pill.matched {
    background: #F0FDF4;
    color: #15803D;
    border-color: #BBF7D0;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--blue) 0%, var(--navy) 100%);
    color: white !important;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.9rem;
    padding: 0.55rem 1.5rem;
    transition: all 0.2s ease;
    letter-spacing: 0.02em;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(27,79,114,0.35);
}

/* ── Primary generate button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--gold) 0%, #A07830 100%);
    font-size: 1rem;
    padding: 0.65rem 2rem;
}

/* ── Tab styling ── */
.stTabs [data-baseweb="tab-list"] {
    background: white;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid var(--border);
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.88rem;
    color: var(--gray);
    padding: 0.4rem 1.2rem;
}
.stTabs [aria-selected="true"] {
    background: var(--navy) !important;
    color: white !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed var(--border);
    border-radius: var(--radius);
    background: var(--light);
}

/* ── Alert boxes ── */
.success-box {
    background: #F0FDF4;
    border: 1px solid #BBF7D0;
    border-left: 4px solid var(--green);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: #14532D;
    font-size: 0.88rem;
    margin: 0.5rem 0;
}
.info-box {
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    border-left: 4px solid #3B82F6;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: #1E40AF;
    font-size: 0.88rem;
    margin: 0.5rem 0;
}
.warning-box {
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-left: 4px solid var(--amber);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: #78350F;
    font-size: 0.88rem;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ══════════════════════════════════════════════════════════════════════════════

defaults = {
    "cover_letter":     "",
    "resume_data":      None,
    "jd_data":          None,
    "ats_result":       None,
    "candidate":        {},
    "company":          {},
    "preferences":      {},
    "history":          [],
    "generated":        False,
    "api_provider":     "anthropic",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## ✉️ AI Cover Letter")
    st.markdown("---")

    # API status
    api_status = check_api_keys()
    if api_status["anthropic"]:
        st.markdown("🟢 **Claude API** connected")
    elif api_status["openai"]:
        st.markdown("🟢 **OpenAI API** connected")
    else:
        st.markdown("🔴 **No API key** detected")
        st.markdown(
            '<div style="background:#1e3a5f;border-radius:8px;padding:0.75rem;font-size:0.8rem;">'
            "Add your API key in <b>.env</b> or Streamlit secrets.<br>"
            "See <b>.env.example</b> for setup."
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### 📋 Quick Stats")

    letters_count = len(st.session_state.history)
    st.metric("Letters Generated", letters_count)

    if st.session_state.ats_result:
        score = st.session_state.ats_result.get("score", 0)
        st.metric("Last ATS Score", f"{score}/100")

    st.markdown("---")
    st.markdown("### ⚙️ Settings")

    # Theme / settings placeholder
    st.selectbox(
        "Default Tone",
        ["Professional", "Executive", "Product Manager Style", "Technical", "Consulting Style", "Startup Style"],
        key="default_tone",
    )

    st.markdown("---")
    st.caption("Built by Mayank Jain · Powered by Claude AI")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN HEADER
# ══════════════════════════════════════════════════════════════════════════════

col_title, col_badge = st.columns([3, 1])
with col_title:
    st.markdown(
        '<div class="app-title">✉️ AI Cover Letter Generator</div>'
        '<div class="app-subtitle">Premium-quality, ATS-optimized cover letters — crafted in seconds.</div>',
        unsafe_allow_html=True,
    )
with col_badge:
    st.markdown("<br>", unsafe_allow_html=True)
    if not api_status["any"]:
        st.warning("⚠️ API key missing")

st.markdown("<br>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════════════════════════════════

tab_generate, tab_ats, tab_history, tab_settings = st.tabs([
    "✍️  Generate Cover Letter",
    "📊  ATS Insights",
    "🕐  History",
    "⚙️  Settings",
])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: GENERATE
# ══════════════════════════════════════════════════════════════════════════════

with tab_generate:

    left_col, right_col = st.columns([1, 1.2], gap="large")

    # ── LEFT COLUMN: Inputs ───────────────────────────────────────────────────
    with left_col:

        # ── SECTION 4: Resume Upload ──────────────────────────────────────────
        st.markdown('<div class="section-header">📄 Resume Upload</div>', unsafe_allow_html=True)
        resume_file = st.file_uploader(
            "Upload your resume (PDF or DOCX) — Required",
            type=["pdf", "docx"],
            key="resume_uploader",
        )

        resume_data = st.session_state.resume_data
        if resume_file:
            with st.spinner("Parsing resume…"):
                try:
                    resume_data = parse_resume(resume_file.read(), resume_file.name)
                    st.session_state.resume_data = resume_data
                    st.markdown(
                        '<div class="success-box">✅ Resume parsed successfully</div>',
                        unsafe_allow_html=True,
                    )
                except Exception as e:
                    st.error(f"Resume parsing error: {e}")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SECTION 1: Candidate Details ─────────────────────────────────────
        st.markdown('<div class="section-header">👤 Candidate Details</div>', unsafe_allow_html=True)

        # Auto-fill from resume if available
        auto_name  = resume_data.get("name", "")  if resume_data else ""
        auto_email = resume_data.get("email", "") if resume_data else ""
        auto_phone = resume_data.get("phone", "") if resume_data else ""
        auto_li    = resume_data.get("linkedin", "") if resume_data else ""
        auto_port  = resume_data.get("portfolio", "") if resume_data else ""

        c1, c2 = st.columns(2)
        with c1:
            cand_name  = st.text_input("Full Name *", value=auto_name or "Mayank Jain")
        with c2:
            cand_email = st.text_input("Email *", value=auto_email)

        c3, c4 = st.columns(2)
        with c3:
            cand_phone = st.text_input("Phone", value=auto_phone)
        with c4:
            cand_linkedin = st.text_input("LinkedIn URL", value=auto_li)

        c5, c6 = st.columns(2)
        with c5:
            cand_portfolio = st.text_input("Portfolio / GitHub (optional)", value=auto_port)
        with c6:
            cand_address = st.text_input("Address (optional)", value="")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SECTION 2: Company Details ────────────────────────────────────────
        st.markdown('<div class="section-header">🏢 Company Details</div>', unsafe_allow_html=True)

        c7, c8 = st.columns(2)
        with c7:
            company_name = st.text_input("Company Name *")
        with c8:
            role_name = st.text_input("Role / Position *")

        c9, c10 = st.columns(2)
        with c9:
            location = st.text_input("Location")
        with c10:
            unknown_mgr = st.checkbox("I don't know the hiring manager", value=True)

        if not unknown_mgr:
            c11, c12 = st.columns(2)
            with c11:
                hiring_manager = st.text_input("Hiring Manager Name")
            with c12:
                hiring_title_input = st.text_input("Hiring Manager Title")
        else:
            hiring_manager = ""
            hiring_title_input = ""

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SECTION 3: Preferences ────────────────────────────────────────────
        st.markdown('<div class="section-header">🎨 Cover Letter Preferences</div>', unsafe_allow_html=True)

        p1, p2 = st.columns(2)
        with p1:
            tone = st.selectbox(
                "Writing Tone",
                ["Professional", "Executive", "Product Manager Style",
                 "Technical", "Consulting Style", "Startup Style"],
                index=0,
            )
        with p2:
            length = st.selectbox("Length", ["Short", "Medium", "Detailed"], index=1)

        st.markdown("**Emphasis Options**")
        col_cb1, col_cb2 = st.columns(2)
        with col_cb1:
            ats_opt   = st.checkbox("ATS Optimized", value=True)
            leadership = st.checkbox("Highlight Leadership", value=False)
            tech_skills = st.checkbox("Highlight Technical Skills", value=False)
        with col_cb2:
            pm_skills    = st.checkbox("Highlight Product/PM", value=False)
            storytelling = st.checkbox("Strong Storytelling", value=True)
            impact        = st.checkbox("Measurable Impact", value=True)

        additional_instructions = st.text_area(
            "Additional Instructions (optional)",
            placeholder='e.g. "Emphasize stakeholder management and agile delivery."',
            height=80,
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SECTION 5: Job Description ────────────────────────────────────────
        st.markdown('<div class="section-header">📋 Job Description (Optional)</div>', unsafe_allow_html=True)

        jd_tab1, jd_tab2 = st.tabs(["Upload File", "Paste Text"])
        jd_file = None
        jd_pasted = ""

        with jd_tab1:
            jd_file = st.file_uploader(
                "Upload JD (PDF, DOCX, or TXT)",
                type=["pdf", "docx", "txt"],
                key="jd_uploader",
            )

        with jd_tab2:
            jd_pasted = st.text_area(
                "Paste job description here",
                height=150,
                placeholder="Paste the full job description text here…",
            )

        jd_data = None
        if jd_file or jd_pasted:
            with st.spinner("Parsing job description…"):
                try:
                    jd_bytes    = jd_file.read() if jd_file else None
                    jd_filename = jd_file.name   if jd_file else ""
                    jd_raw      = extract_jd_text(jd_bytes, jd_filename, jd_pasted)
                    jd_data     = parse_jd(jd_raw)
                    st.session_state.jd_data = jd_data
                    st.markdown(
                        '<div class="success-box">✅ Job description parsed successfully</div>',
                        unsafe_allow_html=True,
                    )
                    if jd_data.get("all_keywords"):
                        st.caption(f"Found {len(jd_data['all_keywords'])} ATS keywords")
                except Exception as e:
                    st.error(f"JD parsing error: {e}")
        else:
            jd_data = st.session_state.jd_data

        st.markdown("<br>", unsafe_allow_html=True)

        # ── GENERATE BUTTON ───────────────────────────────────────────────────
        generate_btn = st.button(
            "🚀  Generate Cover Letter",
            type="primary",
            use_container_width=True,
            disabled=not api_status["any"],
        )

        if not api_status["any"]:
            st.markdown(
                '<div class="warning-box">⚠️ Add an API key in <b>.env</b> to generate letters.</div>',
                unsafe_allow_html=True,
            )

    # ── RIGHT COLUMN: Output ──────────────────────────────────────────────────
    with right_col:

        if generate_btn:
            if not resume_data:
                st.error("Please upload your resume first.")
            elif not company_name or not role_name:
                st.error("Company name and role are required.")
            else:
                # Build structured dicts
                candidate = {
                    "name":      cand_name,
                    "email":     cand_email,
                    "phone":     cand_phone,
                    "linkedin":  cand_linkedin,
                    "portfolio": cand_portfolio,
                    "address":   cand_address,
                }
                company = {
                    "name":            company_name,
                    "role":            role_name,
                    "location":        location,
                    "hiring_manager":  hiring_manager,
                    "hiring_title":    hiring_title_input,
                    "unknown_manager": unknown_mgr,
                }
                preferences = {
                    "tone":                    tone,
                    "length":                  length,
                    "ats_optimized":           ats_opt,
                    "highlight_leadership":    leadership,
                    "highlight_technical":     tech_skills,
                    "highlight_pm":            pm_skills,
                    "storytelling":            storytelling,
                    "measurable_impact":       impact,
                    "additional_instructions": additional_instructions,
                }

                # Store for other tabs
                st.session_state.candidate   = candidate
                st.session_state.company     = company
                st.session_state.preferences = preferences

                # Generate
                with st.spinner("✍️ Crafting your cover letter…"):
                    try:
                        cl = generate_cover_letter(
                            candidate, company, preferences, resume_data, jd_data
                        )
                        st.session_state.cover_letter = cl
                        st.session_state.generated    = True

                        # ATS scoring
                        if resume_data:
                            ats = compute_match_score(
                                resume_data.get("raw_text", ""),
                                jd_data.get("raw_text", "") if jd_data else "",
                            )
                            ats["cl_score"] = estimate_cover_letter_ats_score(
                                cl, jd_data.get("all_keywords", []) if jd_data else []
                            )
                            st.session_state.ats_result = ats

                        # Save to history
                        st.session_state.history.append({
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "company":   company_name,
                            "role":      role_name,
                            "letter":    cl,
                        })

                    except Exception as e:
                        st.error(f"Generation error: {str(e)}")

        # ── Output display ────────────────────────────────────────────────────
        if st.session_state.generated and st.session_state.cover_letter:
            cl_text = st.session_state.cover_letter
            candidate = st.session_state.candidate

            # Header row
            hdr1, hdr2 = st.columns([2, 1])
            with hdr1:
                st.markdown("### 📄 Your Cover Letter")
            with hdr2:
                if st.session_state.ats_result:
                    s = st.session_state.ats_result.get("cl_score", 0)
                    color = score_color(s)
                    st.markdown(
                        f'<div style="text-align:right">'
                        f'<span class="score-badge" style="background:{color}">{s}</span>'
                        f'<br><small style="color:{color};font-weight:600">ATS Score</small>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

            # Editable text area
            edited_letter = st.text_area(
                "Edit your cover letter below:",
                value=cl_text,
                height=520,
                key="cl_editor",
                label_visibility="collapsed",
            )
            st.session_state.cover_letter = edited_letter

            # ── Action buttons ─────────────────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            btn1, btn2, btn3, btn4 = st.columns(4)

            with btn1:
                # PDF download
                pdf_bytes = generate_pdf(edited_letter, candidate)
                fname = f"cover_letter_{safe_filename(st.session_state.company.get('company', 'output'))}_{timestamp()}.pdf"
                st.download_button(
                    "⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=fname,
                    mime="application/pdf",
                    use_container_width=True,
                )

            with btn2:
                # DOCX download
                docx_bytes = generate_docx(edited_letter, candidate)
                fname_docx = fname.replace(".pdf", ".docx")
                st.download_button(
                    "⬇️ Download DOCX",
                    data=docx_bytes,
                    file_name=fname_docx,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )

            with btn3:
                # Copy to clipboard (via JS workaround)
                if st.button("📋 Copy Text", use_container_width=True):
                    st.code(edited_letter, language=None)

            with btn4:
                # Regenerate
                if st.button("🔄 Regenerate", use_container_width=True):
                    st.session_state.generated = False
                    st.rerun()

            # ── Tone improvement ───────────────────────────────────────────
            st.markdown("---")
            tone_col1, tone_col2 = st.columns([2, 1])
            with tone_col1:
                new_tone = st.selectbox(
                    "🎨 Improve Tone",
                    ["Professional", "Executive", "Product Manager Style",
                     "Technical", "Consulting Style", "Startup Style"],
                )
            with tone_col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Apply Tone", use_container_width=True):
                    with st.spinner("Rewriting tone…"):
                        try:
                            rewritten = improve_tone(edited_letter, new_tone)
                            st.session_state.cover_letter = rewritten
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))

            # ── Suggested improvements ─────────────────────────────────────
            st.markdown("---")
            if st.button("💡 Get AI Improvement Suggestions", use_container_width=True):
                with st.spinner("Analysing your cover letter…"):
                    try:
                        suggestions = suggest_improvements(
                            edited_letter,
                            st.session_state.jd_data,
                        )
                        st.markdown("**Suggested Improvements:**")
                        st.markdown(suggestions)
                    except Exception as e:
                        st.error(str(e))

        else:
            # Placeholder state
            st.markdown(
                '<div class="card" style="text-align:center;padding:3rem 2rem;">'
                '<div style="font-size:3rem">✉️</div>'
                '<div style="font-size:1.15rem;font-weight:600;color:#0D1B2A;margin-top:1rem">'
                'Your cover letter will appear here</div>'
                '<div style="color:#6B7280;margin-top:0.5rem;font-size:0.9rem">'
                'Fill in the form on the left and click Generate.</div>'
                '</div>',
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: ATS INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════

with tab_ats:
    st.markdown("### 📊 ATS & Match Analysis")

    ats = st.session_state.ats_result
    resume_data_ats = st.session_state.resume_data
    jd_data_ats     = st.session_state.jd_data

    if not ats:
        st.markdown(
            '<div class="info-box">Generate a cover letter first to see ATS insights.</div>',
            unsafe_allow_html=True,
        )
    else:
        # ── Score cards ───────────────────────────────────────────────────────
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            s = ats.get("score", 0)
            color = score_color(s)
            st.markdown(
                f'<div class="card" style="text-align:center">'
                f'<div style="font-size:0.75rem;font-weight:700;color:#6B7280;letter-spacing:0.1em;text-transform:uppercase">Resume ↔ JD Match</div>'
                f'<div class="score-badge" style="background:{color};margin:0.75rem auto">{s}</div>'
                f'<div style="font-size:0.8rem;color:{color};font-weight:600">{"Excellent" if s>=80 else "Good" if s>=60 else "Moderate" if s>=40 else "Low"}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with sc2:
            cl_s = ats.get("cl_score", 0)
            color2 = score_color(cl_s)
            st.markdown(
                f'<div class="card" style="text-align:center">'
                f'<div style="font-size:0.75rem;font-weight:700;color:#6B7280;letter-spacing:0.1em;text-transform:uppercase">Cover Letter ATS</div>'
                f'<div class="score-badge" style="background:{color2};margin:0.75rem auto">{cl_s}</div>'
                f'<div style="font-size:0.8rem;color:{color2};font-weight:600">{"Excellent" if cl_s>=80 else "Good" if cl_s>=60 else "Needs Work"}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with sc3:
            matched_count = len(ats.get("matched_keywords", []))
            missing_count = len(ats.get("missing_keywords", []))
            st.markdown(
                f'<div class="card" style="text-align:center">'
                f'<div style="font-size:0.75rem;font-weight:700;color:#6B7280;letter-spacing:0.1em;text-transform:uppercase">Keywords</div>'
                f'<div style="font-size:1.8rem;font-weight:800;color:#0D1B2A;margin:0.5rem 0">{matched_count} / {matched_count + missing_count}</div>'
                f'<div style="font-size:0.8rem;color:#6B7280">matched from JD</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        # ── Recommendation ────────────────────────────────────────────────────
        rec = ats.get("recommendation", "")
        if rec:
            st.markdown(
                f'<div class="info-box">💡 {rec}</div>',
                unsafe_allow_html=True,
            )

        # ── Keywords ──────────────────────────────────────────────────────────
        kw_col1, kw_col2 = st.columns(2)

        with kw_col1:
            st.markdown("#### ✅ Matched Keywords")
            matched = ats.get("matched_keywords", [])
            if matched:
                pills = " ".join(f'<span class="kw-pill matched">{kw}</span>' for kw in matched)
                st.markdown(pills, unsafe_allow_html=True)
            else:
                st.caption("No keywords matched yet.")

        with kw_col2:
            st.markdown("#### ❌ Missing Keywords")
            missing = ats.get("missing_keywords", [])
            if missing:
                pills = " ".join(f'<span class="kw-pill missing">{kw}</span>' for kw in missing[:20])
                st.markdown(pills, unsafe_allow_html=True)
            else:
                st.caption("No significant gaps detected.")

        # ── Gap table ─────────────────────────────────────────────────────────
        if resume_data_ats and jd_data_ats:
            st.markdown("#### 📋 Keyword Gap Analysis")
            gaps = keyword_gap_analysis(
                resume_data_ats.get("raw_text", ""),
                jd_data_ats.get("raw_text", ""),
            )
            if gaps:
                import pandas as pd
                df = pd.DataFrame(gaps[:25])
                df["in_resume"] = df["in_resume"].map({True: "✅", False: "❌"})
                df.columns = ["Keyword", "JD Frequency", "In Resume", "Priority"]
                st.dataframe(df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: HISTORY
# ══════════════════════════════════════════════════════════════════════════════

with tab_history:
    st.markdown("### 🕐 Generation History")

    history = st.session_state.history
    if not history:
        st.markdown(
            '<div class="info-box">No letters generated yet in this session.</div>',
            unsafe_allow_html=True,
        )
    else:
        for i, item in enumerate(reversed(history)):
            with st.expander(
                f"📄 {item['company']} — {item['role']}  ·  {item['timestamp']}",
                expanded=(i == 0),
            ):
                st.text_area(
                    "Cover letter",
                    value=item["letter"],
                    height=300,
                    key=f"history_{i}",
                    label_visibility="collapsed",
                )
                cand_h = st.session_state.candidate or {}
                h1, h2 = st.columns(2)
                with h1:
                    pdf_bytes = generate_pdf(item["letter"], cand_h)
                    st.download_button(
                        "⬇️ PDF",
                        data=pdf_bytes,
                        file_name=f"cl_{safe_filename(item['company'])}_{i}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key=f"pdf_hist_{i}",
                    )
                with h2:
                    docx_bytes = generate_docx(item["letter"], cand_h)
                    st.download_button(
                        "⬇️ DOCX",
                        data=docx_bytes,
                        file_name=f"cl_{safe_filename(item['company'])}_{i}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                        key=f"docx_hist_{i}",
                    )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4: SETTINGS
# ══════════════════════════════════════════════════════════════════════════════

with tab_settings:
    st.markdown("### ⚙️ Application Settings")

    col_s1, col_s2 = st.columns(2)

    with col_s1:
        st.markdown("#### 🔑 API Configuration")
        api_provider = st.radio(
            "AI Provider",
            ["Anthropic (Claude)", "OpenAI (GPT-4o)"],
            index=0,
        )

        if "Anthropic" in api_provider:
            anthropic_key_input = st.text_input(
                "Anthropic API Key",
                type="password",
                value=os.getenv("ANTHROPIC_API_KEY", ""),
                placeholder="sk-ant-...",
            )
            if anthropic_key_input:
                os.environ["ANTHROPIC_API_KEY"] = anthropic_key_input
                os.environ["AI_PROVIDER"]       = "anthropic"
                st.success("Anthropic API key set for this session.")
        else:
            openai_key_input = st.text_input(
                "OpenAI API Key",
                type="password",
                value=os.getenv("OPENAI_API_KEY", ""),
                placeholder="sk-...",
            )
            if openai_key_input:
                os.environ["OPENAI_API_KEY"] = openai_key_input
                os.environ["AI_PROVIDER"]    = "openai"
                st.success("OpenAI API key set for this session.")

    with col_s2:
        st.markdown("#### 📁 Session Management")
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.success("History cleared.")

        if st.button("🔄 Reset All", use_container_width=True):
            for k in defaults:
                st.session_state[k] = defaults[k]
            st.success("Session reset.")

    st.markdown("---")
    st.markdown("#### 📖 About")
    st.markdown(
        """
        **AI Cover Letter Generator** by Mayank Jain

        This tool uses large language models (Claude or GPT-4) to generate
        premium-quality, ATS-optimized cover letters tailored to your resume
        and the specific job description.

        **Tech Stack:** Streamlit · Python · Anthropic Claude / OpenAI GPT-4o
        · python-docx · ReportLab · pdfplumber

        **Source:** [GitHub Repository](https://github.com/mayankjain/ai-cover-letter-generator)
        """
    )
