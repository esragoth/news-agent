"""Main FastAPI application entry point."""

from fastapi import FastAPI

from news_agent.config import get_settings
from news_agent.api import routes

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

# Include API routes
app.include_router(routes.router, prefix=settings.api_prefix)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Application startup event handler."""
    print(f"Starting {settings.app_name} v{settings.app_version}")
    print(f"Server running on http://{settings.host}:{settings.port}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    print(f"Shutting down {settings.app_name}")


