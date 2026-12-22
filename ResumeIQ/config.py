import os
from dotenv import load_dotenv

load_dotenv()
APP_NAME = "ResumeIQ"
MAX_PDF_BYTES = 5 * 1024 * 1024
MAX_JOB_CHARS = 15000
MAX_RESUME_CHARS = 18000
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
MAX_OUTPUT_TOKENS = 2500
