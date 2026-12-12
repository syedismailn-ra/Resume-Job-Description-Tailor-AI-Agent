from datetime import datetime, timezone
from typing import Callable

from backend.config import MAX_REVISIONS
from backend.agents.jd_analyst import JDAnalystAgent
from backend.agents.resume_matcher import ResumeMatcherAgent
from backend.agents.resume_writer import ResumeWriterAgent
from backend.agents.cover_letter_writer import CoverLetterWriterAgent
from backend.agents.critic import CriticAgent
from backend.agents.interview_generator import InterviewGeneratorAgent
from backend.services.ollama_service import OllamaService


STAGES = [
    "JD Analysis",
    "Resume Match",
    "Rewrite Bullets",
    "Cover Letter",
    "Critic Review",
    "Revision",
    "Interview Questions",
]


class ResumePipeline:
    def __init__(self, llm: OllamaService):
        self.llm = llm
        self.jd_analyst = JDAnalystAgent(llm)
        self.matcher = ResumeMatcherAgent()
        self.resume_writer = ResumeWriterAgent(llm)
        self.cover_writer = CoverLetterWriterAgent(llm)
        self.critic = CriticAgent(llm)
        self.interview = InterviewGeneratorAgent(llm)

    
    def run(self, resume: str, job_description: str, target_role: str, progress: Callable):
        result = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "revision_count": 0,
        }

        # STAGE 1: JD Analysis
        progress(0, "JD Analysis", "running", "Extracting job requirements")

        jd_analysis = self.jd_analyst.run(job_description, target_role)
        result["jd_analysis"] = jd_analysis

        progress(
            1, "JD Analysis", "completed",
            "Job description analysed",
            output=jd_analysis
        )

        # STAGE 2: Resume Match
        progress(1, "Resume Match", "running", "Comparing resume evidence with requirements")

        match_analysis = self.matcher.run(resume, jd_analysis)
        result["match_analysis"] = match_analysis

        progress(
            2, "Resume Match", "completed",
            "Resume comparison completed",
            output=match_analysis
        )

        # STAGE 3: Rewrite Bullets
        progress(2, "Rewrite Bullets", "running", "Rewriting supported resume bullets")

        rewritten = self.resume_writer.run(
            resume, job_description, jd_analysis, match_analysis
        )
        result["rewritten_resume"] = rewritten

        progress(
            3, "Rewrite Bullets", "completed",
            "Resume bullet rewrite completed",
            output=rewritten
        )

        # STAGE 4: Cover Letter
        progress(3, "Cover Letter", "running", "Drafting tailored cover letter")

        cover_letter = self.cover_writer.run(
            resume, job_description, target_role, jd_analysis
        )
        result["cover_letter"] = cover_letter

        progress(
            4, "Cover Letter", "completed",
            "Cover letter drafted",
            output=cover_letter
        )

        # STAGE 5: Critic Review
        progress(4, "Critic Review", "running", "Reviewing accuracy and relevance")

        critic_review = self.critic.run(
            resume, job_description, rewritten, cover_letter, jd_analysis
        )

        progress(
            5, "Critic Review", "completed",
            f"Initial critic score: {critic_review['score']}/10",
            output=critic_review
        )

        # STAGE 6: Revision
        revisions = []

        for attempt in range(1, MAX_REVISIONS + 1):

            if critic_review.get("pass") and not critic_review.get("unsupported_claims"):
                break

            progress(
                5, "Revision", "running",
                f"Revision attempt {attempt}/{MAX_REVISIONS}"
            )

            rewritten = self.resume_writer.run(
                resume, job_description, jd_analysis, match_analysis,
                previous_output=rewritten,
                critic_feedback=critic_review
            )

            cover_letter = self.cover_writer.run(
                resume, job_description, target_role, jd_analysis,
                previous_letter=cover_letter,
                critic_feedback=critic_review
            )

            new_review = self.critic.run(
                resume, job_description, rewritten, cover_letter, jd_analysis
            )

            revisions.append({
                "attempt": attempt,
                "critic_review": new_review,
                "rewritten_resume": rewritten,
                "cover_letter": cover_letter,
            })

            result["revision_count"] = attempt
            critic_review = new_review

            progress(
                6, "Revision", "completed",
                f"Revision {attempt} reviewed: {critic_review['score']}/10",
                output={
                    "attempt": attempt,
                    "rewritten_resume": rewritten,
                    "cover_letter": cover_letter,
                    "critic_review": critic_review,
                }
            )

        result["rewritten_resume"] = rewritten
        result["cover_letter"] = cover_letter
        result["critic_review"] = critic_review
        result["revision_history"] = revisions

        # STAGE 7: Interview Questions
        progress(6, "Interview Questions", "running", "Preparing likely interview questions")

        interview_questions = self.interview.run(
            resume, job_description, jd_analysis, match_analysis
        )

        result["interview_questions"] = interview_questions

        progress(
            7, "Interview Questions", "completed",
            "Interview preparation generated",
            output=interview_questions
        )

        result["disclaimer"] = (
            "AI-generated content is a draft. Verify every statement before using it. "
            "The match score is an indicative keyword-coverage heuristic, not an ATS prediction."
        )

        return result

