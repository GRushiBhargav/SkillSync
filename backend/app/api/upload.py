# this file is for handling file uploads, specifically for uploading resumes and job descriptions (JDs).
# It defines an API endpoint that accepts a JD as a form field and a resume as a file upload.
# The endpoint validates the inputs and raises appropriate HTTP exceptions if the inputs are invalid.
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.params import Form, File
import os, shutil
from backend.app.database import get_db
from sqlalchemy.orm import Session
from backend.app.models import Resume, JobDescription, generate_uuid
from backend.app.schemas import JobDescriptionInput, UploadResponse
from backend.app.services.extract_text import extract_text

router = APIRouter(
    prefix="/upload",
    tags=["upload"],
)

RESUME_STORAGE_PATH = "./backend/storage/resumes/"


# Endpoint to upload resume and job description
@router.post("/file")
async def upload_resume_and_jd(
    jd: str = Form(...), resume: UploadFile = File(...), db: Session = Depends(get_db)
):

    # Validate JD and resume
    try:
        valitate_jd = JobDescription(description=jd)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid job description: {str(e)}"
        )

    if not resume.filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume format. Only PDF and DOCX are allowed.",
        )

    # Save JD to database
    job = JobDescription(description=valitate_jd.description)
    db.add(job)
    db.commit()
    db.refresh(job)

    # Save resume to disk
    os.makedirs(RESUME_STORAGE_PATH, exist_ok=True)
    resume_id = generate_uuid()
    file_name = f"{resume_id}_{resume.filename}"
    file_path = os.path.join(RESUME_STORAGE_PATH, file_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    resume_record = Resume(
        id=resume_id, resume_name=resume.filename, resume_url=file_path
    )
    db.add(resume_record)
    db.commit()
    db.refresh(resume_record)

    try:
        raw_text = extract_text(file_path)
        resume_record.resume_text = raw_text
        db.commit()
        db.refresh(resume_record)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to extract text from resume: {str(e)}"
        )
        resume_record.status = "text_extraction_failed"
        db.commit()
        db.refresh(resume_record)

    return UploadResponse(
        message="Upload successful",
        job_id=str(job.id),
        resume_id=resume_record.id,
        redirect_url=resume_record.resume_url,
    )
