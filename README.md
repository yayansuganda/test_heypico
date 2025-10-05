# Location Search and Directions App

A fullstack application using FastAPI and React that processes natural language queries to find locations and show directions using Google Maps.

## Features

- Natural language processing for location queries
- Integration with Google Maps Places API and Directions API
- Secure API key handling (backend-only)
- Rate limiting for API usage
- Responsive chat interface
- Embedded maps and direction links

## Setup

### Backend Setup

1. Install Python requirements:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Create .env file in backend directory:
   ```
   GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
   LLM_API_URL=http://localhost:8001/process
   ```

3. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Install Node.js dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Create .env file in frontend directory:
   ```
   VITE_APP_API_URL=http://localhost:8000/api/query
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

### Running Local LLM

1. Make sure your local LLM service is running at http://localhost:8001
2. The LLM should expose an endpoint at `/process` that accepts POST requests
3. Input format: `{ "prompt": "user query string" }`
4. Expected output: 
   ```json
   {
     "location": "lat,lng",
     "type": "place_type",
     "keyword": "search_term",
     "radius": 2000,
     "origin": "optional_starting_point"
   }
   ```

## Security

- Google Maps API key is only stored and used in the backend
- Rate limiting is implemented per IP address (10 requests/minute)
- CORS is configured for frontend access
- Environment variables are used for sensitive data

## Example Queries

- "Find coffee shops near Central Park"
- "Show me directions to the nearest gym from my location"
- "What's the route to JFK Airport from Times Square?"

## Usage Limits

- 10 requests per minute per IP address
- Standard Google Maps API usage limits apply
