from pydantic import BaseModel
from typing import Optional

class Candidate(BaseModel):
    name: str
    personal_email: str
    applied_job_id: str
    interview_status: Optional[str] = None
    credentials_created: bool = False
    documents_verified: bool = False
    final_approval: bool = False