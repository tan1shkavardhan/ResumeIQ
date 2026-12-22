import json
import streamlit as st
from config import APP_NAME, MAX_PDF_BYTES, MAX_JOB_CHARS, MAX_RESUME_CHARS
from utils.pdf_parser import extract_pdf_text, PDFProcessingError
from utils.resume_analyzer import analyze_resume, generate_interview_questions
from utils.report_generator import build_report

st.set_page_config(page_title=APP_NAME, page_icon="📄", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {padding: 1.4rem 1.6rem; border-radius: 16px; background: linear-gradient(120deg,#102a43,#176b87); color: white; margin-bottom: 1.2rem;}
.hero h1 {color:white; margin-bottom:.25rem;}
.metric-card {padding:1rem; border:1px solid #dbe4ee; border-radius:12px; background:#f8fafc;}
.small-note {color:#52616b; font-size:.9rem;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("📄 ResumeIQ")
    st.caption("AI-powered resume analyzer and job matcher")
    st.markdown("---")
    st.subheader("How to use")
    st.markdown("1. Upload a text-based PDF resume.\\n2. Paste the target job description.\\n3. Run the analysis.\\n4. Review gaps and recommendations.\\n5. Generate interview questions or download JSON.")
    st.info("Your resume text is sent to the configured Groq model for analysis. Avoid uploading documents containing information you do not want processed by an external API.")
    st.caption("Scanned PDFs need OCR, which is not included.")

st.markdown('<div class="hero"><h1>ResumeIQ</h1><div>Turn your resume into a targeted, evidence-based job application plan.</div></div>', unsafe_allow_html=True)
st.write("Analyze resume evidence, compare it with a role, identify skill gaps, and prepare for interviews.")

uploaded = st.file_uploader("Upload resume (PDF, maximum 5 MB)", type=["pdf"])
job_description = st.text_area("Job description", height=210, max_chars=MAX_JOB_CHARS,
                               placeholder="Paste the role responsibilities, required skills, and qualifications here.")
analyze_clicked = st.button("Analyze Resume", type="primary", use_container_width=True)

if analyze_clicked:
    if not uploaded:
        st.error("Upload a PDF resume before analyzing.")
    elif not job_description.strip():
        st.error("Enter a job description before analyzing.")
    elif len(uploaded.getvalue()) > MAX_PDF_BYTES:
        st.error("The PDF exceeds the 5 MB limit.")
    else:
        try:
            resume_text = extract_pdf_text(uploaded.getvalue())
            if len(resume_text) > MAX_RESUME_CHARS:
                resume_text = resume_text[:MAX_RESUME_CHARS]
                st.warning("The resume text was truncated to fit the analysis input limit.")
            with st.spinner("Analyzing resume and matching it to the role…"):
                result = analyze_resume(resume_text, job_description)
            st.session_state["resume_text"] = resume_text
            st.session_state["job_description"] = job_description
            st.session_state["analysis"] = result
            st.session_state.pop("interview_questions", None)
        except PDFProcessingError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(str(exc))

result = st.session_state.get("analysis")
if result:
    st.markdown("## Analysis results")
    score = result["match_score"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Estimated role match", f"{score}/100")
    c2.metric("Matching skills", str(len(result["matching_skills"])))
    c3.metric("Potential skill gaps", str(len(result["skill_gaps"])))
    st.progress(score / 100, text="Approximate AI-generated assessment — not a probability of employment.")
    tabs = st.tabs(["Overview", "Job match", "Skill gaps", "Improvements", "Interview prep"])
    with tabs[0]:
        st.subheader("Resume summary")
        st.write(result["resume_summary"])
        st.subheader("Skills identified")
        st.write(", ".join(result["skills"]) if result["skills"] else "No skills were identified.")
        a, b = st.columns(2)
        with a:
            st.subheader("Education")
            st.write(result["education"] or "Not clearly stated in the resume.")
            st.subheader("Work experience")
            st.write(result["work_experience"] or "Not clearly stated in the resume.")
        with b:
            st.subheader("Projects and technical experience")
            st.write(result["projects"] or "Not clearly stated in the resume.")
            st.subheader("Strengths")
            for item in result["strengths"]:
                st.markdown(f"- {item}")
    with tabs[1]:
        st.subheader("Evidence-backed matching skills")
        for item in result["matching_skills"]:
            st.markdown(f"- {item}")
        st.subheader("Requirements not demonstrated")
        st.caption("A missing item means the resume did not demonstrate it; it does not prove the candidate lacks the skill.")
        for item in result["missing_skills"]:
            st.markdown(f"- {item}")
        st.subheader("Relevant experience")
        for item in result["relevant_experience"]:
            st.markdown(f"- {item}")
    with tabs[2]:
        for gap in result["skill_gaps"]:
            with st.expander(gap["skill"]):
                st.write("**Why it matters:**", gap["why_it_matters"])
                st.write("**Practical development step:**", gap["how_to_develop"])
                st.write("**How to demonstrate it honestly:**", gap["how_to_demonstrate"])
    with tabs[3]:
        for section, label in [
            ("summary_suggestions", "Resume summary"),
            ("skills_suggestions", "Technical skills"),
            ("project_suggestions", "Project descriptions"),
            ("achievement_suggestions", "Achievement statements"),
            ("keyword_suggestions", "Relevant keywords"),
            ("formatting_suggestions", "Formatting and readability"),
        ]:
            st.subheader(label)
            for item in result[section]:
                st.markdown(f"- {item}")
    with tabs[4]:
        if st.button("Generate / regenerate 10 interview questions"):
            with st.spinner("Generating tailored interview questions…"):
                try:
                    st.session_state["interview_questions"] = generate_interview_questions(
                        st.session_state["resume_text"], st.session_state["job_description"], result
                    )
                except Exception as exc:
                    st.error(str(exc))
        questions = st.session_state.get("interview_questions", [])
        for i, q in enumerate(questions, 1):
            with st.expander(f"{i}. {q['question']}"):
                st.caption(q["category"])
                st.write(q["why_relevant"])
    report = build_report(result, st.session_state.get("interview_questions", []))
    st.download_button("Download analysis report (JSON)", data=json.dumps(report, indent=2, ensure_ascii=False),
                       file_name="resumeiq_report.json", mime="application/json", use_container_width=True)
