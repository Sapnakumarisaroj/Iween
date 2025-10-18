"""
Flight Search Automation using Playwright and FastAPI
Author: Flight Scraper API
Version: 1.0.0
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
from datetime import datetime
import json
from typing import List, Dict
import asyncio

app = FastAPI(
    title="Flight Search API",
    description="Web scraping API for flight search using Playwright",
    version="1.0.0"
)

async def scrape_flights(origin: str, destination: str, journey_date: str) -> List[Dict]:
    """
    Scrape flight data from budgetticket.in using Playwright
    
    Args:
        origin: Origin city (e.g., "Bangalore")
        destination: Destination city (e.g., "Delhi")
        journey_date: Journey date in YYYY-MM-DD format
        
    Returns:
        List of flight dictionaries with airline, flight_number, departure, arrival, price, etc.
    """
    flights = []
    browser = None
    
    async with async_playwright() as p:
        try:
            print(f"\n{'='*60}")
            print(f"Launching Playwright browser...")
            print(f"{'='*60}")
            
            # Launch browser with Playwright
            browser = await p.chromium.launch(
                headless=False,  # Set to True for production
                args=['--start-maximized']
            )
            
            # Create browser context with custom viewport
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            page = await context.new_page()
            
            # Navigate to the website
            print(f"Navigating to budgetticket.in...")
            await page.goto('https://www.budgetticket.in', wait_until='domcontentloaded', timeout=60000)
            await page.wait_for_timeout(2000)
            
            print(f"Page loaded successfully")
            print(f"Filling search form...")
            
            # Handle Origin Input
            print(f"  - Entering origin: {origin}")
            try:
                # Try multiple possible selectors for origin
                origin_selectors = [
                    'input[placeholder*="From" i]',
                    'input[placeholder*="Origin" i]',
                    'input[name*="from" i]',
                    'input[id*="from" i]',
                    'input[name*="origin" i]',
                    'input[id*="origin" i]'
                ]
                
                origin_input = None
                for selector in origin_selectors:
                    try:
                        origin_input = await page.wait_for_selector(selector, timeout=5000)
                        if origin_input:
                            break
                    except:
                        continue
                
                if not origin_input:
                    raise Exception("Could not find origin input field")
                
                await origin_input.click()
                await origin_input.fill('')
                await origin_input.type(origin, delay=100)
                await page.wait_for_timeout(1500)
                
                # Try to select from dropdown
                try:
                    dropdown_option = await page.wait_for_selector(f'text="{origin}"', timeout=3000)
                    await dropdown_option.click()
                except:
                    await page.keyboard.press('Enter')
                
                await page.wait_for_timeout(500)
                
            except Exception as e:
                print(f"Error filling origin: {e}")
                raise
            
            # Handle Destination Input
            print(f"  - Entering destination: {destination}")
            try:
                destination_selectors = [
                    'input[placeholder*="To" i]',
                    'input[placeholder*="Destination" i]',
                    'input[name*="to" i]',
                    'input[id*="to" i]',
                    'input[name*="destination" i]',
                    'input[id*="destination" i]'
                ]
                
                destination_input = None
                for selector in destination_selectors:
                    try:
                        destination_input = await page.wait_for_selector(selector, timeout=5000)
                        if destination_input:
                            break
                    except:
                        continue
                
                if not destination_input:
                    raise Exception("Could not find destination input field")
                
                await destination_input.click()
                await destination_input.fill('')
                await destination_input.type(destination, delay=100)
                await page.wait_for_timeout(1500)
                
                # Try to select from dropdown
                try:
                    dropdown_option = await page.wait_for_selector(f'text="{destination}"', timeout=3000)
                    await dropdown_option.click()
                except:
                    await page.keyboard.press('Enter')
                
                await page.wait_for_timeout(500)
                
            except Exception as e:
                print(f"Error filling destination: {e}")
                raise
            
            # Handle Date Input
            print(f"  - Entering journey date: {journey_date}")
            try:
                date_selectors = [
                    'input[placeholder*="Date" i]',
                    'input[placeholder*="Departure" i]',
                    'input[name*="date" i]',
                    'input[id*="date" i]',
                    'input[type="date"]'
                ]
                
                date_input = None
                for selector in date_selectors:
                    try:
                        date_input = await page.wait_for_selector(selector, timeout=5000)
                        if date_input:
                            break
                    except:
                        continue
                
                if not date_input:
                    raise Exception("Could not find date input field")
                
                # Parse and format the date
                date_obj = datetime.strptime(journey_date, '%Y-%m-%d')
                
                # Try different date formats
                date_formats = [
                    date_obj.strftime('%d/%m/%Y'),
                    date_obj.strftime('%d-%m-%Y'),
                    date_obj.strftime('%m/%d/%Y'),
                    journey_date  # Original format
                ]
                
                await date_input.click()
                
                for date_format in date_formats:
                    try:
                        await date_input.fill(date_format)
                        break
                    except:
                        continue
                
                await page.wait_for_timeout(500)
                
            except Exception as e:
                print(f"Error filling date: {e}")
                raise
            
            # Click Search Button
            print(f"Clicking search button...")
            try:
                search_selectors = [
                    'button:has-text("Search")',
                    'button:has-text("Find")',
                    'button:has-text("Submit")',
                    'input[type="submit"]',
                    'button[type="submit"]',
                    'a:has-text("Search")'
                ]
                
                search_button = None
                for selector in search_selectors:
                    try:
                        search_button = await page.wait_for_selector(selector, timeout=5000)
                        if search_button:
                            break
                    except:
                        continue
                
                if not search_button:
                    raise Exception("Could not find search button")
                
                await search_button.click()
                
            except Exception as e:
                print(f"Error clicking search button: {e}")
                raise
            
            # Wait for results to load
            print(f"Waiting for flight results to load...")
            await page.wait_for_timeout(5000)
            
            # Try to wait for flight results with multiple selectors
            result_loaded = False
            result_selectors = [
                '.flight-list',
                '.flight-item',
                '.flight-card',
                '[class*="flight"]',
                '[class*="result"]',
                '[class*="listing"]'
            ]
            
            for selector in result_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=10000)
                    result_loaded = True
                    print(f"Found results with selector: {selector}")
                    break
                except:
                    continue
            
            # Wait for network to be idle
            try:
                await page.wait_for_load_state('networkidle', timeout=30000)
            except:
                print("Network idle timeout - proceeding anyway")
            
            await page.wait_for_timeout(3000)
            
            # Extract flight data
            print(f"Extracting flight data...")
            
            # Try multiple selectors to find flight containers
            flight_container_selectors = [
                '.flight-item',
                '.flight-card',
                '.flight-box',
                '[class*="flight-result"]',
                '[class*="flight-list"] > div',
                '[class*="flight"] [class*="card"]',
                'div[class*="flight"]',
                'tr[class*="flight"]'
            ]
            
            flight_elements = []
            for selector in flight_container_selectors:
                flight_elements = await page.query_selector_all(selector)
                if len(flight_elements) > 0:
                    print(f"Found {len(flight_elements)} elements with selector: {selector}")
                    break
            
            if len(flight_elements) == 0:
                print("No flight elements found with standard selectors")
                # Take screenshot for debugging
                await page.screenshot(path='debug_screenshot.png', full_page=True)
                print("Screenshot saved as debug_screenshot.png")
            
            search_datetime = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
            
            # Extract data from each flight element
            for idx, element in enumerate(flight_elements):
                try:
                    flight_data = {}
                    
                    # Extract airline name
                    airline = 'N/A'
                    airline_selectors = [
                        '.airline-name',
                        '[class*="airline"]',
                        'img[alt*="Airlines"]',
                        'img[alt*="Airways"]',
                        '[class*="carrier"]'
                    ]
                    
                    for selector in airline_selectors:
                        try:
                            airline_elem = await element.query_selector(selector)
                            if airline_elem:
                                # Check if it's an image
                                alt_text = await airline_elem.get_attribute('alt')
                                if alt_text:
                                    airline = alt_text.strip()
                                else:
                                    airline = (await airline_elem.inner_text()).strip()
                                break
                        except:
                            continue
                    
                    flight_data['airline'] = airline
                    
                    # Extract flight number
                    flight_number = 'N/A'
                    flight_num_selectors = [
                        '.flight-number',
                        '[class*="flight-num"]',
                        '[class*="flightno"]',
                        '[class*="flight-code"]'
                    ]
                    
                    for selector in flight_num_selectors:
                        try:
                            flight_num_elem = await element.query_selector(selector)
                            if flight_num_elem:
                                flight_number = (await flight_num_elem.inner_text()).strip()
                                break
                        except:
                            continue
                    
                    flight_data['flight_number'] = flight_number
                    
                    # Extract departure time
                    departure = 'N/A'
                    departure_selectors = [
                        '.departure-time',
                        '[class*="departure"]',
                        '.depart',
                        '[class*="dept"]',
                        '[class*="start-time"]'
                    ]
                    
                    for selector in departure_selectors:
                        try:
                            dep_elem = await element.query_selector(selector)
                            if dep_elem:
                                departure = (await dep_elem.inner_text()).strip()
                                break
                        except:
                            continue
                    
                    flight_data['departure'] = departure
                    
                    # Extract arrival time
                    arrival = 'N/A'
                    arrival_selectors = [
                        '.arrival-time',
                        '[class*="arrival"]',
                        '.arrive',
                        '[class*="arrv"]',
                        '[class*="end-time"]'
                    ]
                    
                    for selector in arrival_selectors:
                        try:
                            arr_elem = await element.query_selector(selector)
                            if arr_elem:
                                arrival = (await arr_elem.inner_text()).strip()
                                break
                        except:
                            continue
                    
                    flight_data['arrival'] = arrival
                    
                    # Extract price
                    price = 'N/A'
                    price_selectors = [
                        '.price',
                        '[class*="price"]',
                        '.fare',
                        '[class*="fare"]',
                        '[class*="amount"]',
                        '[class*="cost"]'
                    ]
                    
                    for selector in price_selectors:
                        try:
                            price_elem = await element.query_selector(selector)
                            if price_elem:
                                price = (await price_elem.inner_text()).strip()
                                break
                        except:
                            continue
                    
                    flight_data['price'] = price
                    
                    # Add metadata
                    flight_data['origin'] = origin
                    flight_data['destination'] = destination
                    flight_data['searchdatetime'] = search_datetime
                    
                    # Only add if we found meaningful data
                    if (flight_data['airline'] != 'N/A' or 
                        flight_data['departure'] != 'N/A' or 
                        flight_data['price'] != 'N/A'):
                        flights.append(flight_data)
                        print(f"  Extracted flight {len(flights)}: {airline} - {departure} to {arrival}")
                    
                except Exception as e:
                    print(f"Error extracting data from flight element {idx}: {e}")
                    continue
            
            if len(flights) == 0:
                print("\nNo flights extracted. Possible reasons:")
                print("1. Website structure has changed")
                print("2. No flights available for this route/date")
                print("3. Selectors need to be updated")
                print("\nCheck debug_screenshot.png for details")
            
        except PlaywrightTimeout as e:
            print(f"Timeout error: {e}")
            if page:
                await page.screenshot(path='error_screenshot.png', full_page=True)
            raise HTTPException(status_code=500, detail=f"Timeout during scraping: {str(e)}")
            
        except Exception as e:
            print(f"Error during scraping: {e}")
            if page:
                await page.screenshot(path='error_screenshot.png', full_page=True)
            raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")
        
        finally:
            if browser:
                await browser.close()
                print(f"Browser closed")
    
    return flights


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Flight Search API",
        "version": "1.0.0",
        "description": "Web scraping API for flight search using Playwright",
        "endpoints": {
            "/": "This information page",
            "/flight-search": "Search for flights (GET)",
            "/docs": "Interactive API documentation (Swagger UI)",
            "/redoc": "Alternative API documentation (ReDoc)"
        },
        "example": "/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-15",
        "technology": "FastAPI + Playwright"
    }


@app.get("/flight-search")
async def search_flights(
    origin: str = Query(..., description="Origin city (e.g., Bangalore)", example="Bangalore"),
    destination: str = Query(..., description="Destination city (e.g., Delhi)", example="Delhi"),
    journey_date: str = Query(..., description="Journey date in YYYY-MM-DD format", example="2025-11-15")
):
    """
    Search for flights and return scraped data using Playwright
    
    **Parameters:**
    - **origin**: Departure city name
    - **destination**: Arrival city name  
    - **journey_date**: Date of journey in YYYY-MM-DD format
    
    **Returns:** JSON with list of flights and search metadata
    
    **Example:**
    ```
    GET /flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-15
    ```
    """
    # Validate date format
    try:
        date_obj = datetime.strptime(journey_date, '%Y-%m-%d')
        
        # Check if date is in the future
        if date_obj.date() < datetime.now().date():
            raise HTTPException(
                status_code=400, 
                detail="Journey date must be today or in the future"
            )
            
    except ValueError:
        raise HTTPException(
            status_code=400, 
            detail="Invalid date format. Please use YYYY-MM-DD (e.g., 2025-11-15)"
        )
    
    print(f"\n{'='*60}")
    print(f"NEW FLIGHT SEARCH REQUEST")
    print(f"{'='*60}")
    print(f"Origin: {origin}")
    print(f"Destination: {destination}")
    print(f"Journey Date: {journey_date}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # Scrape flights using Playwright
    flights = await scrape_flights(origin, destination, journey_date)
    
    # Save to JSON file
    output_data = {
        "total_flights": len(flights),
        "search_params": {
            "origin": origin,
            "destination": destination,
            "journey_date": journey_date
        },
        "flights": flights
    }
    
    with open('flight_results.json', 'w', encoding='utf-8') as f:
        json.dump(flights, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"SEARCH COMPLETED")
    print(f"{'='*60}")
    print(f"Total Flights Extracted: {len(flights)}")
    print(f"Results saved to: flight_results.json")
    print(f"{'='*60}\n")
    
    return output_data


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("Starting Flight Search API Server")
    print("="*60)
    print("API will be available at: http://localhost:8000")
    print("API Documentation at: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)