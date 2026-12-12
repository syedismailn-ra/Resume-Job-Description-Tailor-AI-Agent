from backend.services.ollama_service import OllamaService, parse_json_response


class ResumeWriterAgent:
    def __init__(self, llm: OllamaService):
        self.llm = llm

    def run(
        self,
        resume: str,
        job_description: str,
        jd_analysis: dict,
        match_analysis: dict,
        previous_output: dict | None = None,
        critic_feedback: dict | None = None,
    ) -> dict:
        system = (
            "You are an ethical resume editor. Improve clarity and relevance while "
            "preserving facts. NEVER invent employers, job titles, dates, qualifications, "
            "tools, responsibilities, metrics, users, revenue, scale, or outcomes. "
            "If a metric is absent, do not create one. If evidence is insufficient, "
            "keep the wording conservative. Return valid JSON only."
        )
        revision_context = ""
        if previous_output and critic_feedback:
            revision_context = f'''
PREVIOUS DRAFT:
{previous_output}

CRITIC FEEDBACK:
{critic_feedback}

Revise the previous draft in response to valid feedback. Do not introduce unsupported facts.
'''
        user = f'''
Tailor the candidate's existing resume content to the job description.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

JD ANALYSIS:
{jd_analysis}

MATCH ANALYSIS:
{match_analysis}

{revision_context}

Return JSON:
{{
  "rewritten_bullets": [
    {{
      "original": "exact or faithfully shortened source bullet",
      "rewritten": "improved but factually faithful bullet",
      "reason": "brief explanation of the edit"
    }}
  ],
  "profile_summary": "optional concise professional summary grounded in the resume",
  "factuality_notes": ["any details the candidate should verify"]
}}

Rewrite only existing experience/project/achievement statements. Do not create a new project or claim a skill the resume does not support. If there are no clear bullets, return an empty array and explain in factuality_notes.
'''
        result = parse_json_response(self.llm.ask(system, user, max_tokens=3500))
        if not isinstance(result, dict):
            raise ValueError("Resume Writer returned an unexpected response.")
        result.setdefault("rewritten_bullets", [])
        result.setdefault("profile_summary", "")
        result.setdefault("factuality_notes", [])
        return result
