import os
from fastapi import FastAPI, Request
from routes.document import document_router
from routes.auth import auth_router
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
os.makedirs("uploads", exist_ok=True)
from exceptions.base import AppException
from core.config import settings
from fastapi.responses import JSONResponse


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers={"*"},
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(auth_router, prefix="/auth")
app.include_router(document_router, prefix="/documents")

@app.exception_handler(AppException)
async def document_not_found_handler(
    request : Request,
    exc : AppException,
):
    return JSONResponse(
        status_code= exc.status_code,
        content={
            "detail": exc.message
        }
    )

@app.get("/health")
async def health_check():
    """Lightweight endpoint to keep the server awake."""
    return {"status": "ok", "message": "Server is awake"}
