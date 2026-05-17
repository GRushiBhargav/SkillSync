from backend.app.schemas import ResumeExtractionSchema, JDExtractionSchema


def remove_halucination_skills(skills: list, raw_text: str):
    raw_lower = raw_text.lower()
    valid_skills = []
    removed_skills = []
    for skill in skills:
        if skill.lower() in raw_lower:
            valid_skills.append(skill)
        else:
            removed_skills.append(skill)
    return valid_skills, removed_skills


def validate_resume_extraction(extracted: dict, raw_text: str):
    warnings = []
    try:
        validate = ResumeExtractionSchema(**extracted)
    except Exception as e:
        warnings.append(f"Schema validation error: {str(e)}")
        validate = ResumeExtractionSchema()
    validated_dict = validate.model_dump()

    clean_skills, removed_skills = remove_halucination_skills(
        validated_dict["skills"], raw_text
    )
    if removed_skills:
        warnings.append(f"Removed hallucinated skills: {removed_skills}")

    validated_dict["skills"] = clean_skills

    return validated_dict, warnings


def validate_jd_extraction(extracted: dict) -> tuple[dict, list[str]]:
    warnings = []

    try:
        validated = JDExtractionSchema(**extracted)
    except Exception as e:
        warnings.append(f"Schema validation error: {str(e)}")
        validated = JDExtractionSchema()

    return validated.model_dump(), warnings
