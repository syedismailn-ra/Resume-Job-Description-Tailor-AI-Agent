from backend.services.ollama_service import OllamaService, parse_json_response


class CriticAgent:
    def __init__(self, llm: OllamaService):
        self.llm = llm

    def run(
        self,
        resume: str,
        job_description: str,
        rewritten_resume: dict,
        cover_letter: str,
        jd_analysis: dict,
    ) -> dict:
        system = (
            "You are an independent, strict but constructive resume and cover-letter reviewer. "
            "Prioritise factual integrity. Flag any claim not supported by the original resume. "
            "Do not reward keyword stuffing. Return valid JSON only."
        )
        user = f'''
Review these tailored application materials.

ORIGINAL RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

JD ANALYSIS:
{jd_analysis}

REWRITTEN RESUME:
{rewritten_resume}

COVER LETTER:
{cover_letter}

Return:
{{
  "score": 0,
  "pass": false,
  "issues_found": ["specific issue"],
  "suggestions": ["actionable correction"],
  "unsupported_claims": ["claim that is not supported, or empty"],
  "summary": "short overall assessment"
}}

Score from 0 to 10. Consider factual accuracy, relevance, clarity, evidence, and completeness.
Set pass=true only if there are no serious factual concerns and the materials are reasonably clear.
'''
        result = parse_json_response(self.llm.ask(system, user, max_tokens=2500))
        if not isinstance(result, dict):
            raise ValueError("Critic returned an unexpected response.")
        try:
            result["score"] = max(0, min(10, int(result.get("score", 0))))
        except (TypeError, ValueError):
            result["score"] = 0
        result.setdefault("pass", False)
        result.setdefault("issues_found", [])
        result.setdefault("suggestions", [])
        result.setdefault("unsupported_claims", [])
        result.setdefault("summary", "")
        return result
