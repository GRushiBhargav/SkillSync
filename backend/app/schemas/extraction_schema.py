from pydantic import BaseModel,field_validator
from typing import Optional


class ExperienceItem(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    bullets: Optional[list[str]] = []


class ProjectItem(BaseModel):
    name: Optional[str] = None
    tech_stack: Optional[list[str]] = []
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    bullets: Optional[list[str]] = []


class EducationItem(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    grade: Optional[str] = None
    start_year: Optional[str] = None
    end_year: Optional[str] = None


class ResumeExtractionSchema(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: Optional[list[str]] = []
    inferred_skills: Optional[list[str]] = []
    experience: Optional[list[ExperienceItem]] = []
    projects: Optional[list[ProjectItem]] = []
    education: Optional[EducationItem] = None
    awards: Optional[list[str]] = []

@field_validator("skills", "inferred_skills", mode="before")
@classmethod
def must_be_list(cls,value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return value
    raise ValueError("Value must be a string or a list of strings")


class JDExtractionSchema(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    required_skills: Optional[list[str]] = []
    preferred_skills: Optional[list[str]] = []
    responsibilities: Optional[list[str]] = []
    required_experience_years: Optional[str] = None
    required_education: Optional[str] = None
    domain: Optional[str] = None

    @field_validator("required_skills", "preferred_skills", mode="before")
    @classmethod
    def must_be_list(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value]
        return value
