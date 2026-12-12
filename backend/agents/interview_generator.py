from backend.services.ollama_service import OllamaService, parse_json_response


class InterviewGeneratorAgent:
    def __init__(self, llm: OllamaService):
        self.llm = llm

    def run(self, resume: str, job_description: str, jd_analysis: dict, match_analysis: dict) -> dict:
        system = (
            "You are an interview coach. Generate realistic, role-specific questions based "
            "on the supplied job description and candidate evidence. Do not assume facts "
            "about the candidate. Return valid JSON only."
        )
        user = f'''
Generate interview preparation questions.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

JD ANALYSIS:
{jd_analysis}

MATCH ANALYSIS:
{match_analysis}

Return JSON:
{{
  "questions": [
    {{
      "category": "Technical / Project / Experience Gap / Scenario / Behavioural",
      "question": "interview question",
      "why_asked": "what the interviewer is assessing",
      "preparation_hint": "what the candidate should prepare; do not fabricate an answer"
    }}
  ]
}}

Generate 10 to 15 varied questions. Include questions about important missing skills, but do not imply the candidate has those skills.
'''
        result = parse_json_response(self.llm.ask(system, user, max_tokens=3000))
        if not isinstance(result, dict):
            raise ValueError("Interview Generator returned an unexpected response.")
        result.setdefault("questions", [])
        return result
