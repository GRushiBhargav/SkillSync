from backend.app.database import Base
from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.sql import func
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class JobDescription(Base):  
    __tablename__ = "job_descriptions"

    id = Column(String, primary_key=True, default=generate_uuid)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, nullable=False, default="uploaded")


class Resume(Base):  
    __tablename__ = "resumes"

    id = Column(String, primary_key=True, default=generate_uuid)
    resume_name = Column(String, nullable=False)
    resume_url = Column(String, nullable=False)
    resume_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, nullable=False, default="uploaded")
