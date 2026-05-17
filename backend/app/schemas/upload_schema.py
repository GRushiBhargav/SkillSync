from pydantic import BaseModel, field_validator
from typing import Optional


class JobDescriptionInput(BaseModel):
    description: str

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        if not value.strip():
            raise ValueError("JD cannot be empty.")
        if len(value) < 50:
            raise ValueError("JD too short to be valid.")
        return value.strip()


class UploadResponse(BaseModel):
    message: str
    job_id: str
    resume_id: str
    redirect_url: str
    warnings: Optional[list[str]] = []
