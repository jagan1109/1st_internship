from fastapi import APIRouter
from app.models.job import Job
from app.database.mongo import database as db

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.get("/")
async def get_jobs():
    jobs = []

    cursor = db["jobs"].find({"status": "open"})

    async for job in cursor:
        job["_id"] = str(job["_id"])
        jobs.append(job)

    return jobs


@router.post("/")
async def create_job(job: Job):
    job_dict = job.model_dump()  # Use job.dict() if you're using Pydantic v1

    result = await db["jobs"].insert_one(job_dict)

    return {
        "message": "Job created successfully",
        "job_id": str(result.inserted_id)
    }