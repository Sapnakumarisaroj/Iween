from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from typing import Optional
from datetime import datetime, timedelta
import uvicorn
from flight_search_automation import scrape_flights

app = FastAPI(
    title="Flight Search API",
    description="API to scrape flight details from budgetticket.in",
    version="1.0.0"
)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Flight Search API",
        "endpoints": {
            "/flight-search": "Search for flights",
            "/docs": "API documentation"
        },
        "example": "/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-10-18"
    }

@app.get("/flight-search")
async def flight_search(
    origin: str = Query("Bangalore", description="Origin city"),
    destination: str = Query("Delhi", description="Destination city"),
    journey_date: Optional[str] = Query(None, description="Journey date (YYYY-MM-DD)")
):
    """
    Search for flights using Playwright automation
    
    Parameters:
    - **origin**: Origin city (e.g., Bangalore)
    - **destination**: Destination city (e.g., Delhi)
    - **journey_date**: Journey date in YYYY-MM-DD format (optional, defaults to tomorrow)
    
    Returns:
    - List of flight details with airline, flight number, times, and prices
    """
    
    try:
        # Validate date if provided
        if journey_date:
            try:
                datetime.strptime(journey_date, "%Y-%m-%d")
            except ValueError:
                return JSONResponse(
                    status_code=400,
                    content={"error": "Invalid date format. Use YYYY-MM-DD"}
                )
        
        # Run the Playwright scraper
        print(f"\n🚀 API Request: {origin} → {destination} on {journey_date}")
        flights_data = scrape_flights(origin, destination, journey_date)
        
        # Return the scraped data
        return {
            "status": "success",
            "query": {
                "origin": origin,
                "destination": destination,
                "journey_date": journey_date or (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            },
            "total_flights": len(flights_data),
            "flights": flights_data
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Flight Search API Server")
    print("="*60)
    print("\nAPI: http://127.0.0.1:8000")
    print("Docs: http://127.0.0.1:8000/docs")
    print("\n" + "="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000)
