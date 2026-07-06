from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.database.mongo import connect_to_mongo, close_mongo_connection

# Importing your API doors
from app.routes.job_routes import router as job_router
from app.routes.candidate_routes import router as candidate_router
from app.routes.employee_routes import router as employee_router
from app.routes.chat_routes import chat_router  # <-- NEW AI CHAT ROUTER

load_dotenv()

app = FastAPI(title="PESU HR System")

# Security middleware so React can talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allows any website to connect during testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Database Startup/Shutdown Logic ---
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

# --- Registering the Routes ---
app.include_router(job_router, prefix="/api")
app.include_router(candidate_router, prefix="/api")
app.include_router(employee_router, prefix="/api")
app.include_router(chat_router, prefix="/api")