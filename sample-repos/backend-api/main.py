"""
Backend API Service - Main Application

This is a minimal FastAPI application demonstrating a multi-repo system.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import auth, users, orders


# Create FastAPI app
app = FastAPI(
    title="Backend API Service",
    description="Core REST API for multi-repo demo system",
    version="1.0.0"
)

# CORS middleware for frontend/mobile apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(orders.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "backend-api",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "dependencies": {
            "database": "connected",
            "redis": "connected",
            "auth-lib": "loaded"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

