from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import requests
import time
import logging
import json
from typing import Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
logger.info("Starting application...")
logger.info(f"Environment variables loaded. GOOGLE_MAPS_API_KEY present: {bool(os.getenv('GOOGLE_MAPS_API_KEY'))}")
logger.info(f"Current working directory: {os.getcwd()}")

if not os.getenv('GOOGLE_MAPS_API_KEY'):
    logger.error("GOOGLE_MAPS_API_KEY not found in environment variables")
    raise ValueError("GOOGLE_MAPS_API_KEY must be set in .env file")

# --- CONFIG ---
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:8001/process")
USAGE_LIMIT_PER_MIN = 10

# --- RATE LIMITING ---
user_usage: Dict[str, list] = {}

def check_rate_limit(ip: str) -> bool:
    now = time.time()
    window = 60  # seconds
    usage = user_usage.get(ip, [])
    usage = [t for t in usage if now - t < window]
    if len(usage) >= USAGE_LIMIT_PER_MIN:
        return False
    usage.append(now)
    user_usage[ip] = usage
    return True

# --- FASTAPI APP ---
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/test")
async def test_endpoint():
    logger.info("Test endpoint called")
    return {
        "status": "ok",
        "google_maps_key_present": bool(GOOGLE_MAPS_API_KEY),
        "google_maps_key_length": len(GOOGLE_MAPS_API_KEY) if GOOGLE_MAPS_API_KEY else 0,
        "env_vars": {
            "LLM_API_URL": os.getenv("LLM_API_URL"),
            # Don't log the actual API key, just its presence
            "GOOGLE_MAPS_API_KEY_SET": bool(os.getenv("GOOGLE_MAPS_API_KEY"))
        }
    }

class PromptRequest(BaseModel):
    prompt: str

class MapResponse(BaseModel):
    map_url: str
    directions_url: str
    summary: Any

@app.post("/api/query", response_model=MapResponse)
async def process_query(req: Request, body: PromptRequest):
    try:
        logger.info(f"Processing query: {body.prompt}")
        logger.info(f"Client IP: {req.client.host}")
        
        ip = req.client.host
        if not check_rate_limit(ip):
            logger.warning(f"Rate limit exceeded for IP: {ip}")
            raise HTTPException(status_code=429, detail="Rate limit exceeded.")
        
        if not GOOGLE_MAPS_API_KEY:
            logger.error("Google Maps API key not set")
            raise HTTPException(status_code=500, detail="Google Maps API key not set.")
            
        logger.info("API key validation passed")
        
        # For testing, using hardcoded coordinates for Sumbawa Barat
        structured = {
            "location": "-8.4892749,116.8899994",
            "type": "hospital",
            "keyword": "rumah sakit asy syifa",
            "radius": 5000
        }
        logger.info(f"Using structured query: {structured}")

        # Google Maps Places API
        place_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            "key": GOOGLE_MAPS_API_KEY,
            "location": structured["location"],
            "radius": structured["radius"],
            "type": structured["type"],
            "keyword": structured["keyword"]
        }
        
        logger.info("Making request to Google Places API")
        places_response = requests.get(place_url, params=params, timeout=10)
        places = places_response.json()
        
        logger.info(f"Places API response status: {places.get('status')}")
        if places.get("status") != "OK":
            error_msg = f"Places API error: {places.get('status')} - {places.get('error_message', 'Unknown error')}"
            logger.error(error_msg)
            raise HTTPException(status_code=500, detail=error_msg)
        
        if not places.get("results"):
            logger.warning("No places found")
            raise HTTPException(status_code=404, detail="No places found in this location")
            
        best = places["results"][0]
        logger.info(f"Found place: {best.get('name')}")
        
        dest_latlng = f"{best['geometry']['location']['lat']},{best['geometry']['location']['lng']}"
        directions_url = f"https://www.google.com/maps/dir/?api=1&destination={dest_latlng}"
        embed_url = f"https://www.google.com/maps/embed/v1/directions?key={GOOGLE_MAPS_API_KEY}&destination={dest_latlng}"
        
        if "origin" in structured:
            directions_url += f"&origin={structured['origin']}"
            embed_url += f"&origin={structured['origin']}"
            
        return MapResponse(
            map_url=embed_url,
            directions_url=directions_url,
            summary=best
        )
        
    except HTTPException as he:
        logger.error(f"HTTP Exception: {he.detail}")
        raise he
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    try:
        # For testing, using hardcoded coordinates for Sumbawa Barat
        structured = {
            "location": "-8.4892749,116.8899994",
            "type": "hospital",
            "keyword": "rumah sakit asy syifa",
            "radius": 5000
        }
        logger.debug(f"Structured query: {structured}")

        # Google Maps Places API
        place_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            "key": GOOGLE_MAPS_API_KEY,
            "location": structured["location"],
            "radius": structured["radius"],
            "type": structured["type"],
            "keyword": structured["keyword"]
        }
        logger.debug(f"Making Places API request with params: {json.dumps(params)}")
        
        places_response = requests.get(place_url, params=params, timeout=10)
        places = places_response.json()
        logger.debug(f"Places API response: {json.dumps(places)}")
        
        if places.get("status") != "OK":
            raise Exception(f"Places API error: {places.get('status')} - {places.get('error_message', 'Unknown error')}")
        
        if not places.get("results"):
            raise Exception("No places found.")
            
        best = places["results"][0]
        dest_latlng = f"{best['geometry']['location']['lat']},{best['geometry']['location']['lng']}"
        
        # Generate URLs
        directions_url = f"https://www.google.com/maps/dir/?api=1&destination={dest_latlng}"
        embed_url = f"https://www.google.com/maps/embed/v1/directions?key={GOOGLE_MAPS_API_KEY}&destination={dest_latlng}"
        
        if "origin" in structured:
            directions_url += f"&origin={structured['origin']}"
            embed_url += f"&origin={structured['origin']}"
            
        logger.debug("Successfully generated response")
        return MapResponse(map_url=embed_url, directions_url=directions_url, summary=best)
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))