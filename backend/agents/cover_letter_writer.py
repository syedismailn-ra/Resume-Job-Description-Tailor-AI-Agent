from backend.services.ollama_service import OllamaService


class CoverLetterWriterAgent:
    def __init__(self, llm: OllamaService):
        self.llm = llm

    def run(
        self,
        resume: str,
        job_description: str,
        target_role: str,
        jd_analysis: dict,
        previous_letter: str = "",
        critic_feedback: dict | None = None,
    ) -> str:
        system = (
            "You write honest, concise, professional cover letters. Use only facts in "
            "the candidate's resume. Do not invent names, employers, dates, achievements, "
            "metrics, qualifications, or years of experience. Use placeholders for unknown "
            "recipient/company names. Return the letter text only."
        )
        revision = ""
        if previous_letter and critic_feedback:
            revision = f'''
PREVIOUS COVER LETTER:
{previous_letter}

CRITIC FEEDBACK:
{critic_feedback}

Improve the letter using valid feedback while preserving factual accuracy.
'''
        user = f'''
Write a tailored cover letter for: {target_role or jd_analysis.get("role_title", "the advertised role")}.

CANDIDATE RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

EXTRACTED ROLE REQUIREMENTS:
{jd_analysis}

{revision}

Requirements:
- 250 to 400 words.
- Explain the genuine connection between the candidate's evidence and role.
- Do not claim professional experience for personal or academic projects.
- Be transparent about gaps where relevant, without unnecessarily highlighting every gap.
- Use [Hiring Manager] and [Company Name] where details are unknown.
- Do not invent the candidate's name or contact details.
'''
        return self.llm.ask(system, user, max_tokens=1800, temperature=0.35)
