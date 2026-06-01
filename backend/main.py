import os
import webbrowser

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from contextlib import asynccontextmanager

from database import create_indexes
from routers import auth, admin, doctor, patient, prescription, reports

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create indexes
    await create_indexes()
    yield
    # Shutdown: cleanup if needed

app = FastAPI(title="Smart Hospital API", lifespan=lifespan)

@app.on_event("startup")
async def open_browser_on_startup():
    # Only open the browser in the actual running Uvicorn process
    if os.getenv("UVICORN_RUN_MAIN", "true").lower() != "true":
        return
    webbrowser.open("http://127.0.0.1:8000/docs")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(doctor.router)
app.include_router(patient.router)
app.include_router(prescription.router)
app.include_router(reports.router)

@app.get("/favicon.ico")
async def favicon() -> Response:
    return Response(status_code=204)

@app.get("/")
async def root():
    return {"message": "Smart Hospital API", "docs": "/docs"}

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)
