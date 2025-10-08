# job_matcher/job_matcher.py

from llm_client import LLMClient
from db_manager import DatabaseManager
from typing import Dict, Any, Optional
import json


def extract_job_requirements(
    job_description: str, llm_client: LLMClient, db: DatabaseManager
) -> int:
    """
    Extracts requirements from a job description using LLM and stores them.
    Returns a dictionary of extracted requirements.
    """
    prompt = """Given the following job description, extract the list of requirements.
The system should evaluate candidates on:

1. **Skills** - Technical and soft skills required for the job
2. **Experience** - Years of relevant experience needed
3. **Location** - for an assessement of Geographic compatibility
4. **Education** - Degree requirements
5. **Certifications** - Professional certifications requirements

The response should be a JSON object following this template:

```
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
    "education": "Master degree or above"
    certifications: []
}
```

Job description:

"""

    prompt = f"{prompt}{job_description}"
    # Generate response with LLM
    response = llm_client.generate_json_response(
        prompt=prompt,
    )

    job_id = db.save_job_requirements(
        job_description=job_description,
        requirements=response,
    )

    return job_id


def evaluate_resume_on_requirement(
    llm_client: LLMClient,
    resume: str,
    requirement: str,
) -> Dict[str, Any]:
    """
    Generate match status with explanation for a single requirement.
    Returns JSON object with:
    - match_status (enum: "low", "medium", "high", "strong")
    - explanation (string)
    """
    prompt = f"""
You are a hiring match analyst. Analyze the resume and determine if it matches the requirement.

Resume:
{resume}

Requirement:
{requirement}

Return only valid JSON with:
{{"match_status": "low|medium|high|strong", "explanation": "a human-readable justification"}}
    """

    result = llm_client.generate_json_response(
        prompt=prompt,
    )
    # json_schema='{"match_status": "low|medium|high|strong", "explanation": "string"}',

    try:
        result = json.loads(result)

        if (
            result["match_status"] != "low"
            and result["match_status"] != "medium"
            and result["match_status"] != "high"
            and result["match_status"] != "strong"
        ):
            raise ValueError(
                f"Invalid match status returned from the llm {result['match_status']}"
            )
        if not result["explanation"]:
            raise ValueError(f"Missing explanation from the llm result {result}")

        return {
            "match_status": result["match_status"],
            "explanation": result["explanation"],
        }
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from LLM: {e}")


# Matches resume to a job by evaluating against each requirement.
# Returns a dict with:
# - match_scores: list of match status per requirement
# - overall_score: percentage (0-100)
def match_resume_to_job(
    job_id: int, resume_text: str, llm_client: LLMClient, db: DatabaseManager
) -> Dict[str, Any]:
    # Get job requirements
    requirements = db.get_job_requirements_by_id(job_id)
    if not requirements:
        raise RuntimeError(f"Job ID {job_id} not found in database.")

    try:
        parsed_requirements = json.loads(requirements)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from LLM: {e}")

    skills = parsed_requirements["skills"]
    experience = parsed_requirements["experience"]
    location = parsed_requirements["location"]
    education = parsed_requirements["education"]
    certifications = parsed_requirements["certifications"]

    requirements = []

    # Transform the structed requirements into a list of string representing the requirements
    # TODO: don't do , keep the report split by category

    for skill in skills:
        str_skill = f"Skill: {skill['skill_name']}, {skill['description']}"
        requirements.append(str_skill)

    for cert in certifications:
        str_cert = f"Certification: {cert}"
        requirements.append(str_cert)

    match_results = []
    total_match_score = 0
    for req in requirements:
        match_response = evaluate_resume_on_requirement(
            llm_client=llm_client, resume=resume_text, requirement=req
        )
        match_status = match_response["match_status"]
        explanation = match_response["explanation"]
        match_results.append(
            {
                "requirement": req,
                "match_status": match_status,
                "explanation": explanation,
            }
        )
        # Convert match status to integer (1–4)
        status_val = {"low": 1, "medium": 2, "high": 3, "strong": 4}[match_status]
        total_match_score += status_val
    # Compute average score
    avg_score = (total_match_score / (len(requirements * 4))) * 100

    return {"match_results": match_results, "overall_score": round(avg_score, 2)}
