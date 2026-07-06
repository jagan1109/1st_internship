from pydantic import BaseModel

class Job(BaseModel):
    title: str
    department: str
    campus: str
    job_description: str