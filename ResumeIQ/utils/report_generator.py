from datetime import datetime, timezone

def build_report(analysis: dict, interview_questions: list | None = None) -> dict:
    return {
        "application": "ResumeIQ",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "notice": "AI-generated assessment; match score is approximate and is not a probability of employment.",
        "analysis": analysis,
        "interview_questions": interview_questions or [],
    }
