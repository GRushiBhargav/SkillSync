# this file is for handling file uploads, specifically for uploading resumes and job descriptions (JDs).
# It defines an API endpoint that accepts a JD as a form field and a resume as a file upload.
# The endpoint validates the inputs and raises appropriate HTTP exceptions if the inputs are invalid.
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.params import Form, File
import os, shutil, json
from backend.app.database import get_db
from sqlalchemy.orm import Session
from backend.app.models import Resume, JobDescription, generate_uuid, Extraction
from backend.app.schemas import JobDescriptionInput, UploadResponse
from backend.app.services.extract_text import extract_text
from backend.app.services.extraction import extract_resume_data, extract_jd_data
from backend.app.services.validation import (
    validate_jd_extraction,
    validate_resume_extraction,
    remove_halucination_skills,
)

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
        valitate_jd = JobDescriptionInput(description=jd)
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
        resume_record.status = "text_extraction_failed"
        db.commit()
        raise HTTPException(
            status_code=500, detail=f"Failed to extract text from resume: {str(e)}"
        )
    try:
        extracted_jd = extract_jd_data(valitate_jd.description)
        extracted_resume = extract_resume_data(resume_record.resume_text)

        extraction_result = Extraction(
            job_id=job.id,
            resume_id=resume_record.id,
            jd_json=json.dumps(extracted_jd),
            resume_json=json.dumps(extracted_resume),
            status="extracted",
        )
        db.add(extraction_result)
        db.commit()
    except Exception as e:
        extraction_result = Extraction(
            job_id=job.id,
            resume_id=resume_record.id,
            jd_json=json.dumps(extracted_jd) if "extracted_jd" in locals() else None,
            resume_json=(
                json.dumps(extracted_resume) if "extracted_resume" in locals() else None
            ),
            status="extraction_failed",
        )
        db.add(extraction_result)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to extract data: {str(e)}")

    try:
        jd_extracted = extract_jd_data(valitate_jd.description)
        resume_extracted = extract_resume_data(resume_record.resume_text)

        # Validate both
        jd_validated, jd_warnings = validate_jd_extraction(jd_extracted)
        resume_validated, resume_warnings = validate_resume_extraction(
            resume_extracted, resume_record.resume_text
        )

        # Combine all warnings
        all_warnings = jd_warnings + resume_warnings

        extraction = Extraction(
            job_id=job.id,
            resume_id=resume_record.id,
            jd_json=json.dumps(jd_validated),
            resume_json=json.dumps(resume_validated),
            warnings=json.dumps(all_warnings),  # ← store warnings
            status="extracted",
        )
        db.add(extraction)
        db.commit()

    except Exception as e:
        extraction = Extraction(
            job_id=job.id,
            resume_id=resume_record.id,
            jd_json="{}",
            resume_json="{}",
            warnings=json.dumps([str(e)]),
            status="extraction_failed",
        )
        db.add(extraction)
        db.commit()
        raise HTTPException(status_code=500, detail=f"AI extraction failed: {str(e)}")

    # Step 8 — Return response
    return UploadResponse(
        message="Upload successful",
        job_id=str(job.id),
        resume_id=str(resume_record.id),
        redirect_url=f"/analyze/{job.id}/{resume_record.id}",
        warnings=all_warnings,  # ← return warnings to user
    )
