from backend.services.ollama_service import OllamaService, parse_json_response


class JDAnalystAgent:
    def __init__(self, llm: OllamaService):
        self.llm = llm

    def run(self, job_description: str, target_role: str = "") -> dict:
        system = (
            "You are a careful recruitment analyst. Extract only information supported "
            "by the job description. Do not infer requirements that are not stated. "
            "Return valid JSON only."
        )
        user = f'''
Analyse this job description.

Target role supplied by user: {target_role or "Not supplied"}

JOB DESCRIPTION:
{job_description}

Return this JSON structure:
{{
  "role_title": "string",
  "seniority_level": "Entry / Junior / Mid / Senior / Lead / Not specified",
  "must_have_skills": ["skill"],
  "nice_to_have_skills": ["skill"],
  "tools_and_technologies": ["tool"],
  "responsibilities": ["responsibility"],
  "experience_requirements": ["requirement"],
  "top_keywords": ["keyword"]
}}

Keep lists concise, specific and deduplicated. Do not add skills just because they are common in this industry.
'''
        result = parse_json_response(self.llm.ask(system, user, max_tokens=2500))
        if not isinstance(result, dict):
            raise ValueError("JD Analyst returned an unexpected response.")
        for key in (
            "must_have_skills", "nice_to_have_skills", "tools_and_technologies",
            "responsibilities", "experience_requirements", "top_keywords"
        ):
            if not isinstance(result.get(key), list):
                result[key] = []
        return result
