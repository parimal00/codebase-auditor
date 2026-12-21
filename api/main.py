from fastapi import FastAPI

from api.routes.audit import router as audit_router

app = FastAPI(
    title="AI Codebase Auditor",
    description="AI-powered codebase analysis API",
    version="1.0.0",
)

app.include_router(audit_router)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI Codebase Auditor API is running",
    }