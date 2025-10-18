import json
from datetime import datetime, timedelta
import pytz
from playwright.sync_api import sync_playwright

def scrape_flights(origin="Bangalore", destination="Delhi", journey_date=None):
    flights_data = []
    
    # SET DATE TO 7 DAYS AHEAD
    if journey_date is None:
        journey_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    print(f"\n{'='*60}")
    print(f"Starting Flight Search Automation")
    print(f"Origin: {origin}")
    print(f"Destination: {destination}")
    print(f"Journey Date: {journey_date}")
    print(f"{'='*60}\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.set_default_timeout(30000)

        try:
            print("Step 1: Loading budgetticket.in...")
            page.goto("https://www.budgetticket.in", wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            print("✓ Website loaded")
            
            # Try multiple possible selectors for origin
            print(f"\nStep 2: Finding and filling origin field...")
            origin_selectors = [
                "#fromCity", "input[name='origin']", "input[placeholder*='From']",
                "input[placeholder*='Origin']", "input[id*='from']", "input[id*='origin']",
                "input[name*='from']", "#origin", "input[type='text']:first-of-type"
            ]
            
            origin_field = None
            for selector in origin_selectors:
                try:
                    element = page.wait_for_selector(selector, timeout=2000, state="visible")
                    if element:
                        origin_field = element
                        print(f"✓ Found origin field: {selector}")
                        break
                except:
                    continue
            
            if not origin_field:
                raise Exception("Origin field not found")
            
            origin_field.click()
            page.wait_for_timeout(500)
            origin_field.fill(origin)
            page.wait_for_timeout(2000)
            
            # Try to select from dropdown
            try:
                page.keyboard.press("ArrowDown")
                page.wait_for_timeout(300)
                page.keyboard.press("Enter")
            except:
                page.keyboard.press("Enter")
            
            page.wait_for_timeout(1000)
            print(f"✓ Origin entered: {origin}")
            
            # Find destination field
            print(f"\nStep 3: Finding and filling destination field...")
            dest_selectors = [
                "#toCity", "input[name='destination']", "input[placeholder*='To']",
                "input[placeholder*='Destination']", "input[id*='to']", "input[id*='destination']",
                "input[name*='to']", "#destination"
            ]
            
            dest_field = None
            for selector in dest_selectors:
                try:
                    element = page.wait_for_selector(selector, timeout=2000, state="visible")
                    if element:
                        dest_field = element
                        print(f"✓ Found destination field: {selector}")
                        break
                except:
                    continue
            
            if not dest_field:
                raise Exception("Destination field not found")
            
            dest_field.click()
            page.wait_for_timeout(500)
            dest_field.fill(destination)
            page.wait_for_timeout(2000)
            
            try:
                page.keyboard.press("ArrowDown")
                page.wait_for_timeout(300)
                page.keyboard.press("Enter")
            except:
                page.keyboard.press("Enter")
            
            page.wait_for_timeout(1000)
            print(f"✓ Destination entered: {destination}")
            
            # Step 4: Fill date field - FIXED
            print(f"\nStep 4: Finding and filling date field...")
            date_selectors = [
                "input[name='departureDate']",
                "#departureDate", 
                "input[placeholder*='Departure']",
                "input[placeholder*='Date']", 
                "input[type='date']", 
                "input[id*='date']"
            ]
            
            date_field = None
            for selector in date_selectors:
                try:
                    element = page.query_selector(selector)
                    if element and element.is_visible():
                        date_field = element
                        print(f"✓ Found date field: {selector}")
                        
                        # Click to activate
                        date_field.click()
                        page.wait_for_timeout(1000)
                        
                        # Clear existing value
                        page.keyboard.press("Control+A")
                        page.wait_for_timeout(300)
                        
                        # Type the date
                        date_field.type(journey_date, delay=100)
                        page.wait_for_timeout(1000)
                        
                        # Press Tab to move to next field (triggers validation)
                        page.keyboard.press("Tab")
                        page.wait_for_timeout(1000)
                        
                        print(f"✓ Date entered: {journey_date}")
                        break
                except Exception as e:
                    print(f"  Failed with {selector}: {str(e)}")
                    continue
            
            if not date_field:
                print("⚠ Date field not found")
            
            # Take screenshot before search
            page.screenshot(path="c:\\Iween\\before_search.png")
            print("✓ Screenshot before search: c:\\Iween\\before_search.png")

            # Step 5: Click search button - ENHANCED
            print("\nStep 5: Clicking search button...")
            
            # Try multiple methods to submit the form
            search_clicked = False
            
            # Method 1: Find and click submit button
            search_selectors = [
                "button:has-text('Search Flight')",
                "button:has-text('Search')",
                "input[type='submit']",
                "button[type='submit']",
                ".search-btn",
                ".search-button",
                "#searchButton",
                "button.btn-primary"
            ]
            
            for selector in search_selectors:
                try:
                    btn = page.query_selector(selector)
                    if btn and btn.is_visible():
                        print(f"✓ Found search button: {selector}")
                        
                        # Wait a moment
                        page.wait_for_timeout(1000)
                        
                        # Click using JavaScript as fallback
                        page.evaluate("arguments[0].click()", btn)
                        search_clicked = True
                        print("✓ Search button clicked")
                        break
                except Exception as e:
                    print(f"  Failed with {selector}: {str(e)}")
                    continue
            
            # Method 2: Press Enter on the page
            if not search_clicked:
                print("⚠ Search button not found, trying Enter key...")
                page.keyboard.press("Enter")
                page.wait_for_timeout(500)
                page.keyboard.press("Enter")
            
            # Method 3: Submit the form directly
            if not search_clicked:
                print("⚠ Trying to submit form directly...")
                try:
                    form = page.query_selector("form")
                    if form:
                        page.evaluate("arguments[0].submit()", form)
                        print("✓ Form submitted via JavaScript")
                except:
                    pass
            
            # Step 6: Wait for navigation - ENHANCED
            print("\nStep 6: Waiting for results page...")
            
            initial_url = page.url
            print(f"Initial URL: {initial_url}")
            
            # Wait for URL change OR new content to load
            try:
                # Wait for navigation with longer timeout
                page.wait_for_load_state("networkidle", timeout=20000)
                print("✓ Page loaded")
            except:
                print("⚠ Network idle timeout, checking current state...")
            
            page.wait_for_timeout(3000)
            
            final_url = page.url
            print(f"Final URL: {final_url}")
            
            # Check if we're still on homepage
            if final_url == initial_url or final_url == "https://www.budgetticket.in/" or final_url == "https://www.budgetticket.in":
                print("\n❌ PROBLEM: Still on homepage - search did not submit!")
                print("\n🔍 DEBUGGING:")
                
                # Check for error messages
                page_text = page.inner_text("body")
                if "select" in page_text.lower() or "required" in page_text.lower():
                    print("⚠ Possible validation error on form")
                
                # Save debugging screenshot
                page.screenshot(path="c:\\Iween\\stuck_on_homepage.png", full_page=True)
                print("✓ Screenshot saved: c:\\Iween\\stuck_on_homepage.png")
                
                # Try one more time with different approach
                print("\n🔄 Attempting alternative search method...")
                
                # Look for the actual clickable search element
                page.wait_for_timeout(2000)
                
                # Try clicking anything with "search" text
                all_buttons = page.query_selector_all("button, input[type='submit'], a")
                for btn in all_buttons:
                    try:
                        text = btn.inner_text().lower()
                        if "search" in text or "find" in text:
                            print(f"Found button with text: {btn.inner_text()}")
                            btn.click()
                            page.wait_for_timeout(5000)
                            
                            if page.url != initial_url:
                                print(f"✓ Success! Now at: {page.url}")
                                break
                    except:
                        continue
            
            # Save final state
            page.wait_for_timeout(3000)
            page.screenshot(path="c:\\Iween\\results_page.png", full_page=True)
            print("✓ Screenshot: c:\\Iween\\results_page.png")
            
            with open("c:\\Iween\\results_page.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("✓ Page HTML: c:\\Iween\\results_page.html")
            
            # Check if we reached results page
            if page.url == initial_url:
                print("\n❌ FAILED: Could not navigate to results page")
                print("\n📋 NEXT STEPS:")
                print("1. Check c:\\Iween\\stuck_on_homepage.png")
                print("2. Manually test the search on budgetticket.in")
                print("3. The site may require:")
                print("   - Specific date format")
                print("   - Calendar date picker interaction")
                print("   - JavaScript events to enable search button")
                print("\nKeeping browser open for 30 seconds for manual inspection...")
                page.wait_for_timeout(30000)
                return flights_data

            # Step 7: Extract flight data - ENHANCED
            print("\nStep 7: Extracting flight data...")
            
            # Check page content first
            page_text = page.inner_text("body").lower()
            if "no flight" in page_text or "no result" in page_text:
                print("⚠ Page says 'No flights found'")
                return flights_data
            
            # Try comprehensive list of selectors
            flight_selectors = [
                ".flight-listing", ".flight-card", ".flight-item", ".flight-details",
                ".flight-result", ".flight-info", ".flight-data", ".flight-row",
                "[class*='flight']", "[class*='result']", "[class*='card']",
                "div[class*='result']", "li[class*='flight']", "tr[class*='flight']",
                ".result-item", ".search-result", ".booking-item"
            ]
            
            flights = []
            matched_selector = None
            
            for selector in flight_selectors:
                try:
                    elements = page.query_selector_all(selector)
                    if len(elements) > 0:
                        # Check if elements have meaningful content
                        first_text = elements[0].inner_text().strip()
                        if len(first_text) > 20:  # Has substantial content
                            flights = elements
                            matched_selector = selector
                            print(f"✓ Found {len(flights)} elements with: {selector}")
                            print(f"  First element preview: {first_text[:100]}...")
                            break
                except:
                    continue
            
            if not flights:
                print("\n⚠ No flight elements found with standard selectors")
                print("\n🔍 Analyzing page structure...")
                
                # Look for any divs with classes
                all_divs = page.query_selector_all("div[class]")
                print(f"Total divs with classes: {len(all_divs)}")
                
                # Look for common patterns
                print("\nSearching for flight-related content...")
                for div in all_divs[:50]:  # Check first 50 divs
                    text = div.inner_text().strip()
                    if any(airline in text for airline in ["IndiGo", "Air India", "SpiceJet", "Vistara", "AirAsia"]):
                        class_name = div.get_attribute("class")
                        print(f"  ✓ Found flight content in: {class_name}")
                        print(f"    Text preview: {text[:150]}")
                        
                        # Try to use this div's class
                        flights = page.query_selector_all(f".{class_name.split()[0]}")
                        if flights:
                            matched_selector = f".{class_name.split()[0]}"
                            print(f"\n✓ Using discovered selector: {matched_selector}")
                            break
            
            if not flights:
                print("\n✗ Could not find any flight data")
                print("\n📋 Manual inspection needed:")
                print("1. Check: c:\\Iween\\results_page.png")
                print("2. Check: c:\\Iween\\results_page.html")
                print("3. Search for airline names in the HTML")
                return flights_data
            
            # Extract flight details
            print(f"\n✓ Extracting from {len(flights)} flight elements...")
            current_utc = datetime.now(pytz.UTC).isoformat()
            
            for idx, flight in enumerate(flights[:25], 1):
                try:
                    # Get all text for debugging
                    flight_full_text = flight.inner_text()
                    
                    def get_text(element, selectors_list):
                        for sel in selectors_list:
                            try:
                                elem = element.query_selector(sel)
                                if elem:
                                    text = elem.inner_text().strip()
                                    if text:
                                        return text
                            except:
                                continue
                        return "N/A"
                    
                    # Enhanced selectors
                    airline = get_text(flight, [
                        ".airline-name", ".airline", ".carrier-name", ".flight-airline",
                        "h3", "h4", "h5", ".name", "[class*='airline']", "[class*='carrier']"
                    ])
                    
                    flight_number = get_text(flight, [
                        ".flight-number", ".flight-no", ".flight-code", ".flight-id",
                        "span[class*='number']", "span[class*='code']", "[class*='flight-no']"
                    ])
                    
                    departure = get_text(flight, [
                        ".departure-time", ".dept-time", ".departure", ".dep-time",
                        ".time:first-of-type", "[class*='departure']", "[class*='dept']"
                    ])
                    
                    arrival = get_text(flight, [
                        ".arrival-time", ".arr-time", ".arrival", ".arr",
                        ".time:last-of-type", "[class*='arrival']", "[class*='arr']"
                    ])
                    
                    price = get_text(flight, [
                        ".price", ".fare", ".amount", ".cost", ".rate",
                        "[class*='price']", "[class*='fare']", "[class*='amount']"
                    ])
                    
                    # If we got mostly N/A, try regex extraction from full text
                    if airline == "N/A":
                        import re
                        airline_match = re.search(r'(IndiGo|Air India|SpiceJet|Vistara|AirAsia|Go First)', flight_full_text)
                        if airline_match:
                            airline = airline_match.group(1)
                    
                    if flight_number == "N/A":
                        import re
                        flight_num_match = re.search(r'([A-Z0-9]{2}-\d{3,4}|[A-Z]{2}\d{3,4})', flight_full_text)
                        if flight_num_match:
                            flight_number = flight_num_match.group(1)
                    
                    if departure == "N/A" or arrival == "N/A":
                        import re
                        times = re.findall(r'\d{2}:\d{2}', flight_full_text)
                        if len(times) >= 2:
                            departure = times[0] if departure == "N/A" else departure
                            arrival = times[1] if arrival == "N/A" else arrival
                    
                    if price == "N/A":
                        import re
                        price_match = re.search(r'₹[\d,]+', flight_full_text)
                        if price_match:
                            price = price_match.group(0)
                    
                    # Only add if we have at least airline or price
                    if airline != "N/A" or price != "N/A":
                        flight_info = {
                            "airline": airline,
                            "flight_number": flight_number,
                            "departure": departure,
                            "arrival": arrival,
                            "price": price,
                            "origin": origin,
                            "destination": destination,
                            "searchdatetime": current_utc
                        }
                        
                        flights_data.append(flight_info)
                        print(f"  [{idx:2d}] {airline:20s} {flight_number:10s} | {departure} → {arrival} | {price}")
                    else:
                        print(f"  [{idx:2d}] Skipped - insufficient data")
                    
                except Exception as e:
                    print(f"  [✗] Error extracting flight {idx}: {str(e)}")
                    continue

            print(f"\n{'='*60}")
            print(f"Total Flights Extracted: {len(flights_data)}")
            print(f"{'='*60}\n")

        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            page.screenshot(path="c:\\Iween\\error_screenshot.png", full_page=True)
        
        finally:
            # Only wait if the page is still open
            try:
                print("\nClosing browser in 10 seconds...")
                page.wait_for_timeout(10000)
            except Exception:
                pass
            browser.close()

    # Save to JSON file
    output_file = "c:\\Iween\\flight_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(flights_data, f, indent=4, ensure_ascii=False)
    
    print(f"✓ Results saved to: {output_file}")
    print(f"Total Flights Extracted: {len(flights_data)}")
    
    return flights_data


if __name__ == "__main__":
    results = scrape_flights()
    
    # Print summary
    if results:
        print("\n" + "="*60)
        print("EXTRACTED FLIGHTS:")
        print("="*60)
        for flight in results:
            print(f"{flight['airline']} {flight['flight_number']} | {flight['departure']} → {flight['arrival']} | {flight['price']}")
