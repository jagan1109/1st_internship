from pydantic import BaseModel

class Employee(BaseModel):
    name: str
    official_email: str
    employee_id: str
    role: str
    department: str