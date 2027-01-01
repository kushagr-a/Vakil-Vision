from fastapi import APIRouter, HTTPException


analysis_router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)