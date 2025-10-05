from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import logging
import uvicorn

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# --- CONFIG ---
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
logger.info(f"Google Maps API Key loaded: {bool(GOOGLE_MAPS_API_KEY)}")

# --- FASTAPI APP ---
app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PromptRequest(BaseModel):
    prompt: str

@app.get("/test")
async def test_endpoint():
    logger.info("Test endpoint called")
    return {
        "status": "ok",
        "google_maps_key_exists": bool(GOOGLE_MAPS_API_KEY),
        "env_vars": dict(os.environ)
    }

@app.post("/api/test")
async def test_post(body: PromptRequest):
    logger.info(f"Received prompt: {body.prompt}")
    return {
        "received_prompt": body.prompt,
        "google_maps_key_exists": bool(GOOGLE_MAPS_API_KEY)
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="debug")