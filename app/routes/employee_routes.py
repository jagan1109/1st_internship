from fastapi import APIRouter
from app.database.mongo import database as db

router = APIRouter(prefix="/api", tags=["Employees"])


@router.get("/employees")
async def get_employees():
    employees = []

    cursor = db["employees"].find({"status": "onboarded"})

    async for employee in cursor:
        employee["_id"] = str(employee["_id"])
        employees.append(employee)

    return employees