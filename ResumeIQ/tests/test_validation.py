import pytest
from utils.resume_analyzer import _validate_analysis, _validate_questions, analyze_resume
from utils.groq_client import request_json, AIServiceError
from utils.report_generator import build_report

def valid_payload():
    return {
        "resume_summary": "Python developer student",
        "skills": ["Python", "SQL"],
        "education": "BTech",
        "work_experience": "",
        "projects": "API project",
        "strengths": ["Relevant project"],
        "areas_to_improve": [],
        "match_score": 72,
        "matching_skills": ["Python"],
        "missing_skills": ["Docker not demonstrated"],
        "relevant_experience": ["API project"],
        "skill_gaps": [{"skill":"Docker","why_it_matters":"Deployment","how_to_develop":"Containerize an app","how_to_demonstrate":"Document a real project"}],
        "summary_suggestions": [],
        "skills_suggestions": [],
        "project_suggestions": [],
        "achievement_suggestions": [],
        "keyword_suggestions": [],
        "formatting_suggestions": []
    }

def test_match_score_validation():
    assert _validate_analysis(valid_payload())["match_score"] == 72
    payload = valid_payload()
    payload["match_score"] = 101
    with pytest.raises(AIServiceError):
        _validate_analysis(payload)
    payload["match_score"] = "not-a-number"
    with pytest.raises(AIServiceError):
        _validate_analysis(payload)

def test_invalid_model_json_shape():
    with pytest.raises(AIServiceError):
        _validate_analysis([])
    with pytest.raises(AIServiceError):
        _validate_questions({"questions": "not a list"})

def test_empty_and_malformed_interview_questions():
    with pytest.raises(AIServiceError):
        _validate_questions({"questions": []})
    with pytest.raises(AIServiceError):
        _validate_questions({"questions": [{"question": "Only one"}]})

def test_empty_job_description():
    with pytest.raises(ValueError):
        analyze_resume("A sufficiently long resume text containing skills and projects.", " ")

def test_missing_api_key():
    import utils.groq_client as client
    original = client.GROQ_API_KEY
    client.GROQ_API_KEY = ""
    try:
        with pytest.raises(AIServiceError, match="API key is missing"):
            request_json("system", "user")
    finally:
        client.GROQ_API_KEY = original

def test_report_contains_analysis_and_questions():
    report = build_report({"match_score": 72}, [])
    assert report["analysis"]["match_score"] == 72
    assert report["interview_questions"] == []
