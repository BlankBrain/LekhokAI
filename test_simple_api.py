from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from clerk_only_auth_middleware import get_current_user_required
from fastapi import Depends
from typing import Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="KarigorAI API Test", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "https://localhost:3000",
        "https://localhost:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*", "X-Clerk-Token"],
)

@app.get("/health")
def health_check():
    """Basic health check endpoint"""
    return {"status": "healthy", "message": "Simple API test"}

@app.get("/characters")
async def get_characters(request: Request, current_user: Dict[str, Any] = Depends(get_current_user_required)):
    """Test characters endpoint"""
    return {
        "characters": [
            {"id": "himu", "name": "Himu"},
            {"id": "default_character_for_mvp", "name": "Default Character"}
        ],
        "user": current_user
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)