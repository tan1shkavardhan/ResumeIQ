# ResumeIQ — AI-Powered Resume Analyzer and Job Matcher

ResumeIQ is a Streamlit mini project that extracts text from a PDF resume and uses the configured Groq-hosted language model to provide evidence-based resume analysis, approximate job matching, skill-gap suggestions, resume improvements, and tailored interview questions.

## Problem statement
Candidates often struggle to understand how clearly their resume demonstrates a job's requirements. ResumeIQ provides a structured, explainable starting point for reviewing that alignment.

## Objectives
- Extract text from a text-based PDF resume.
- Analyze resume content without inventing credentials.
- Compare demonstrated evidence with a supplied job description.
- Suggest practical skill development and honest resume improvements.
- Generate 10 role-specific interview questions.
- Export results to JSON.

## Features
- PDF upload validation (5 MB maximum), extraction, and low-text/scanned-PDF detection.
- Resume summary, skills, education, experience, projects, strengths, and improvement areas.
- Approximate AI-generated match score from 0–100.
- Evidence-backed matches and requirements not demonstrated.
- Skill-gap development and demonstration suggestions.
- Resume improvement suggestions.
- On-demand interview-question generation.
- JSON report download.
- Defensive API error handling and automated tests that do not call the live API.

## Technology stack
Python, Streamlit, Groq Python SDK, `openai/gpt-oss-20b` by default, pypdf, python-dotenv, pytest.

## Architecture
1. `app.py`: Streamlit UI and session state.
2. `utils/pdf_parser.py`: PDF validation and text extraction.
3. `utils/groq_client.py`: Groq SDK integration, structured JSON request, and error normalization.
4. `utils/resume_analyzer.py`: prompt construction and model-output validation.
5. `utils/report_generator.py`: JSON report packaging.
6. `config.py`: environment configuration and limits.

## Workflow
Upload PDF → validate/extract text → paste job description → request combined resume/job analysis → validate JSON → render results → optionally request interview questions → download JSON report.

## Windows installation
Install Python 3.10 or newer and Git if needed.

Open PowerShell in the extracted `ResumeIQ` folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` in a text editor and set your own key:

```dotenv
GROQ_API_KEY=your_actual_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Do not include quotation marks unless required by your shell/editor. Never commit `.env` or share it in screenshots.

## Run the app
```powershell
streamlit run app.py
```
Streamlit prints a local URL, normally `http://localhost:8501`.

## Run tests
```powershell
pytest -q
```
Tests mock or bypass live API requests and do not need a real Groq API key. Test results should be reported only after running the command in your environment.

## Streamlit Community Cloud deployment
1. Push the project to a Git repository without `.env`.
2. Create a Streamlit Community Cloud app pointing to `app.py`.
3. In the app's **Secrets** settings, add:
   ```toml
   GROQ_API_KEY = "your_actual_groq_api_key"
   GROQ_MODEL = "openai/gpt-oss-20b"
   ```
4. Deploy. The app reads the environment via `python-dotenv` locally; on Streamlit Cloud, add the following near the top of `config.py` if your deployment requires explicit secrets loading:
   ```python
   import streamlit as st
   if not os.getenv("GROQ_API_KEY") and "GROQ_API_KEY" in st.secrets:
       os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
   if not os.getenv("GROQ_MODEL") and "GROQ_MODEL" in st.secrets:
       os.environ["GROQ_MODEL"] = st.secrets["GROQ_MODEL"]
   ```
   Configure secrets in the dashboard; do not commit them to Git.

## Common errors
- **Missing API key:** Set `GROQ_API_KEY` in `.env` or deployment secrets.
- **401/authentication:** Check that the key is valid and active.
- **429/rate limit/quota:** Wait until quota is available; the app does not retry indefinitely.
- **Model unavailable:** Set `GROQ_MODEL` to a model available to your Groq account.
- **Scanned PDF:** Use a text-based/exported PDF; OCR is not included.
- **PDF too large:** Keep the file at or below 5 MB.
- **No extracted text:** Try exporting the resume from its source document to PDF rather than scanning it.
- **Dependency errors:** Use a fresh virtual environment and install `requirements.txt`.

## Security and privacy
- Never commit API keys. Do not log resume contents or secrets.
- Resume text is sent to Groq when analysis is requested. Review the provider's terms and privacy practices before using real personal data.
- Treat resumes and job descriptions as untrusted text. The system prompt instructs the model to ignore embedded instructions.
- Model output is parsed as JSON and validated before rendering; arbitrary model output is not inserted as HTML.
- This project is not an employment decision tool. Review recommendations manually.

## Limitations
- Scanned PDFs require OCR, which is not implemented.
- The match score is an approximate model assessment and may vary between runs.
- Results depend on the quality of resume text, job description, selected model, and provider availability.
- No model training, retrieval-augmented generation (RAG), or objective hiring prediction is implemented.
- Live API behavior cannot be verified without valid credentials and available model access.

## Future enhancements
- Optional OCR for scanned PDFs.
- Add citations to specific resume passages for each assessment.
- Support DOCX resumes.
- Add deterministic keyword overlap alongside the LLM assessment.
- Add downloadable PDF report and accessibility/usability tests.
