import json
from config import GROQ_API_KEY, GROQ_MODEL, MAX_OUTPUT_TOKENS

class AIServiceError(RuntimeError):
    pass

def request_json(system_prompt: str, user_prompt: str) -> dict:
    if not GROQ_API_KEY:
        raise AIServiceError("Groq API key is missing. Add GROQ_API_KEY to your local .env file or Streamlit Cloud secrets.")
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY, timeout=45.0, max_retries=0)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=MAX_OUTPUT_TOKENS,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        parsed = json.loads(content or "")
        if not isinstance(parsed, dict):
            raise AIServiceError("The AI returned an unexpected response format. Please try again.")
        return parsed
    except AIServiceError:
        raise
    except Exception as exc:
        message = str(exc).lower()
        if "401" in message or "authentication" in message or "api key" in message:
            raise AIServiceError("Groq authentication failed. Check GROQ_API_KEY in your environment.") from exc
        if "429" in message or "rate limit" in message or "quota" in message:
            raise AIServiceError("Groq rate limit or quota reached. Wait and try again later; no automatic retries were made.") from exc
        if "model" in message and ("not found" in message or "access" in message or "unavailable" in message):
            raise AIServiceError(f"The configured model '{GROQ_MODEL}' may be unavailable to this account. Set GROQ_MODEL to a model available in your Groq console.") from exc
        if "json" in message or "decode" in message:
            raise AIServiceError("The AI response was not valid JSON. Please try the request again.") from exc
        raise AIServiceError("Could not contact Groq or complete the request. Check your connection and model configuration, then try again.") from exc
