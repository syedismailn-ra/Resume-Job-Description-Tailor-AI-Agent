import re


def _normalise(value: str) -> str:
    return re.sub(r"[^a-z0-9+#.]+", " ", value.lower()).strip()


class ResumeMatcherAgent:
    """Evidence-based keyword matcher with a transparent heuristic score."""

    def run(self, resume: str, jd_analysis: dict) -> dict:
        resume_norm = _normalise(resume)

        must = jd_analysis.get("must_have_skills", [])
        nice = jd_analysis.get("nice_to_have_skills", [])
        tools = jd_analysis.get("tools_and_technologies", [])

        def classify(items):
            matched, missing = [], []
            for item in items:
                skill = str(item).strip()
                if not skill:
                    continue
                # Use a normalised substring check; multiword skills must appear as a phrase.
                if _normalise(skill) in resume_norm:
                    matched.append({"skill": skill, "evidence": "Keyword/phrase found in supplied resume"})
                else:
                    missing.append({"skill": skill, "evidence": "No clear keyword/phrase found"})
            return matched, missing

        must_matched, must_missing = classify(must)
        nice_matched, nice_missing = classify(nice)
        tools_matched, tools_missing = classify(tools)

        must_rate = len(must_matched) / max(len(must), 1)
        nice_rate = len(nice_matched) / max(len(nice), 1) if nice else 1.0
        tool_rate = len(tools_matched) / max(len(tools), 1) if tools else 1.0

        # Weighted coverage score, not an ATS prediction.
        score = round(70 * must_rate + 20 * nice_rate + 10 * tool_rate)
        score = min(100, max(0, score))

        return {
            "match_score": score,
            "score_method": (
                "Heuristic coverage: 70% must-have skills, 20% preferred skills, "
                "10% tools/technologies. Presence is based on phrase matching, not "
                "proof of proficiency."
            ),
            "matched_skills": must_matched + nice_matched + tools_matched,
            "missing_skills": must_missing + nice_missing + tools_missing,
            "weak_skills": [],
            "disclaimer": (
                "This is an indicative keyword-coverage score, not an ATS score or "
                "a prediction of hiring success. A keyword match does not prove competence."
            ),
        }
