"""
PlaceIT Backend — main.py
FastAPI + MySQL
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn, os

from database import engine, Base
from routers import auth, students, companies, jobs, applications, notifications, stats, admin, external

Base.metadata.create_all(bind=engine)

app = FastAPI(title="PlaceIT API", version="1.0.0", docs_url="/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads/resumes", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth.router,          prefix="/api/auth",          tags=["Auth"])
app.include_router(students.router,      prefix="/api/students",      tags=["Students"])
app.include_router(companies.router,     prefix="/api/companies",     tags=["Companies"])
app.include_router(jobs.router,          prefix="/api/jobs",          tags=["Jobs"])
app.include_router(applications.router,  prefix="/api/applications",  tags=["Applications"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(stats.router,         prefix="/api/stats",         tags=["Statistics"])
app.include_router(admin.router,         prefix="/api/admin",         tags=["Admin"])
app.include_router(external.router,      prefix="/api/external",      tags=["Insights"])

from fastapi.responses import FileResponse

# --- Serve Frontend ---
frontend_path = os.path.join(os.path.dirname(os.getcwd()), "frontend")
if not os.path.exists(frontend_path):
    frontend_path = "frontend"

@app.get("/admin")
async def admin_page():
    return FileResponse(os.path.join(frontend_path, "admin-login.html"))

@app.get("/login")
async def login_page():
    return FileResponse(os.path.join(frontend_path, "student-login.html"))

@app.get("/dashboard")
async def dashboard_page():
    return FileResponse(os.path.join(frontend_path, "app.html"))

if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

@app.get("/health")
def health(): return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
