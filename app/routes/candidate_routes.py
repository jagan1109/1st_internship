from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from bson import ObjectId

from app.database.mongo import database as db
from app.agents.onboarding_graph import hr_ai_engine

router = APIRouter()


class Candidate(BaseModel):
    name: str
    email: EmailStr
    department: str
    campus: str


@router.post("/api/apply")
async def apply_candidate(candidate: Candidate):
    candidates_collection = db["candidates"]

    candidate_dict = candidate.dict()
    result = await candidates_collection.insert_one(candidate_dict)
    candidate_id = result.inserted_id

    initial_state = {
        "name": candidate.name,
        "email": candidate.email,
        "department": candidate.department,
        "campus": candidate.campus,
        "status": "Application Received",
        "logs": [],
    }

    final_state = hr_ai_engine.invoke(initial_state)

    update_result = await candidates_collection.update_one(
        {"_id": candidate_id},
        {
            "$set": {
                "status": final_state["status"],
                "logs": final_state["logs"],
            }
        },
    )

    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Candidate record not found after insert.")

    return {
        "message": "Candidate application processed successfully.",
        "candidate_id": str(candidate_id),
        "status": final_state["status"],
        "logs": final_state["logs"],
    }