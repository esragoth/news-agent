"""API route handlers."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def api_root():
    """API root endpoint."""
    return {"message": "News Agent API", "version": "0.1.0"}


