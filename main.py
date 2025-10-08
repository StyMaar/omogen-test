from db_manager import DatabaseManager
from job_matcher import extract_job_requirements, match_resume_to_job


class MockLLMClientForJobRequirementExtraction:
    def generate_json_response(self, prompt: str, max_tokens: int = 2048) -> str:
        return """
        {
        "skills": [{
            "skill_name": "programming",
            "description": "being able to maintain and extend a codebase"
        },
        {
            "skill_name": "debugging",
            "description": "debug issues found in production"
        },{
            "skill_name": "management",
            "description": "be the senior in a team with 3 juniors"
        }],
        "experience": 4,
        "location": "Paris",
        "education": "Master degree or above",
        "certifications": []
        }
        """


class MockLLMClientForResumeRequirementMatching:
    def generate_json_response(self, prompt: str, max_tokens: int = 256) -> str:
        return """
        {"match_status": "high", "explanation": "a human-readable justification"}
        """


def main():
    db_manager = DatabaseManager()

    job_description = ""  # just use an empty job description here since it's not going to be processed anyway

    job_id = extract_job_requirements(
        job_description, MockLLMClientForJobRequirementExtraction(), db_manager
    )

    resume = (
        ""  # just use an empty resume here since it's not going to be processed anyway
    )

    result = match_resume_to_job(
        job_id, resume, MockLLMClientForResumeRequirementMatching(), db_manager
    )

    print(f"Overall score: {result['overall_score']}")


if __name__ == "__main__":
    main()
