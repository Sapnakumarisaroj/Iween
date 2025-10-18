"""
Gemini Integration for Intelligent Webpage Summarization
Author: TripGain Assignment
Description: Fetches webpage content, cleans it, and uses Gemini 2.5 Flash for analysis
"""

import google.generativeai as genai
import requests
from bs4 import BeautifulSoup
import re
import sys

# ============================================================================
# CONFIGURATION
# ============================================================================

# Replace with your actual Gemini API key
GEMINI_API_KEY = "YOUR_API_KEY_HERE"

# Choose one URL to analyze
URLS = {
    1: "https://en.wikipedia.org/wiki/Artificial_intelligence",
    2: "https://www.bbc.com/news/technology",
    3: "https://edition.cnn.com/business"
}

# ============================================================================
# STEP 1: WEB SCRAPING AND CLEANING
# ============================================================================

def fetch_webpage(url):
    """
    Fetches webpage content from the given URL
    
    Args:
        url (str): The webpage URL to fetch
        
    Returns:
        str: Raw HTML content
    """
    try:
        print(f"[INFO] Fetching webpage: {url}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        print("[SUCCESS] Webpage fetched successfully")
        return response.text
    except requests.RequestException as e:
        print(f"[ERROR] Failed to fetch webpage: {e}")
        sys.exit(1)


def clean_html(html_content, url):
    """
    Cleans HTML content by removing scripts, styles, navigation, and irrelevant elements
    
    Args:
        html_content (str): Raw HTML content
        url (str): Original URL (used to determine cleaning strategy)
        
    Returns:
        str: Cleaned text content
    """
    print("[INFO] Cleaning HTML content...")
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove unwanted tags
    unwanted_tags = ['script', 'style', 'nav', 'header', 'footer', 
                     'aside', 'iframe', 'noscript', 'form']
    for tag in unwanted_tags:
        for element in soup.find_all(tag):
            element.decompose()
    
    # Remove unwanted classes and ids (common navigation/sidebar elements)
    unwanted_patterns = ['menu', 'nav', 'sidebar', 'footer', 'header', 
                         'advertisement', 'ad-', 'cookie', 'popup']
    for pattern in unwanted_patterns:
        for element in soup.find_all(class_=re.compile(pattern, re.I)):
            element.decompose()
        for element in soup.find_all(id=re.compile(pattern, re.I)):
            element.decompose()
    
    # Extract main content based on URL
    if "wikipedia.org" in url:
        # For Wikipedia, focus on main content
        main_content = soup.find('div', {'id': 'mw-content-text'})
        if main_content:
            soup = main_content
    elif "bbc.com" in url or "cnn.com" in url:
        # For news sites, focus on article content
        articles = soup.find_all(['article', 'main'])
        if articles:
            soup = BeautifulSoup(''.join(str(a) for a in articles), 'html.parser')
    
    # Extract text
    text = soup.get_text(separator=' ', strip=True)
    
    # Clean up whitespace and special characters
    text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single space
    text = re.sub(r'\n+', '\n', text)  # Multiple newlines to single
    text = text.strip()
    
    # Limit text length (Gemini has token limits)
    max_chars = 15000  # Adjust based on content
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
        print(f"[INFO] Content truncated to {max_chars} characters")
    
    print(f"[SUCCESS] Content cleaned. Length: {len(text)} characters")
    return text


# ============================================================================
# STEP 2: GEMINI INTEGRATION
# ============================================================================

def configure_gemini(api_key):
    """
    Configures Gemini API with the provided key
    
    Args:
        api_key (str): Gemini API key
    """
    try:
        genai.configure(api_key=api_key)
        print("[SUCCESS] Gemini API configured")
    except Exception as e:
        print(f"[ERROR] Failed to configure Gemini API: {e}")
        sys.exit(1)


def create_custom_prompt(content):
    """
    Creates a well-structured custom prompt for Gemini
    
    Args:
        content (str): Cleaned webpage content
        
    Returns:
        str: Complete prompt for Gemini
    """
    prompt = f"""You are an expert analyst specializing in technology, business, and AI trends. 

Your task is to analyze the following webpage content and provide a structured, insightful summary.

**Instructions:**
1. Read and understand the core themes, trends, and key information presented in the content
2. Create a summary with EXACTLY 3-5 bullet points that capture:
   - Major developments, innovations, or events discussed
   - Key stakeholders, companies, or technologies mentioned
   - Significant impacts, challenges, or opportunities highlighted
   - Emerging patterns or shifts in the industry/topic
3. Each bullet point should be concise (1-2 sentences) but substantive
4. After the summary, provide ONE insight line that:
   - Interprets the overall theme or trend
   - Offers a forward-looking perspective
   - Connects the dots between different points
   - Goes beyond mere description to analytical interpretation

**Output Format (STRICT):**
Summary:
• <bullet point 1>
• <bullet point 2>
• <bullet point 3>
• <bullet point 4 - if applicable>
• <bullet point 5 - if applicable>

Insight:
<single analytical sentence about what these points collectively suggest>

**Content to Analyze:**
{content}

**Important:** Focus on substance over style. Avoid generic statements. Be specific, analytical, and insightful. Use professional, clear language."""

    return prompt


def analyze_with_gemini(content):
    """
    Sends content to Gemini 2.5 Flash for analysis
    
    Args:
        content (str): Cleaned webpage content
        
    Returns:
        str: Gemini's response (summary + insight)
    """
    try:
        print("[INFO] Sending content to Gemini 2.5 Flash...")
        
        # Initialize the model
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Create custom prompt
        prompt = create_custom_prompt(content)
        
        # Generate response
        response = model.generate_content(prompt)
        
        print("[SUCCESS] Analysis received from Gemini")
        return response.text
        
    except Exception as e:
        print(f"[ERROR] Gemini analysis failed: {e}")
        sys.exit(1)


# ============================================================================
# STEP 3: OUTPUT FORMATTING AND SAVING
# ============================================================================

def format_and_save_output(analysis_result):
    """
    Formats the output and saves to file
    
    Args:
        analysis_result (str): Raw response from Gemini
    """
    # Clean up the result
    result = analysis_result.strip()
    
    # Print to console
    print("\n" + "="*70)
    print("ANALYSIS RESULT")
    print("="*70 + "\n")
    print(result)
    print("\n" + "="*70 + "\n")
    
    # Save to file
    try:
        with open('summary_output.txt', 'w', encoding='utf-8') as f:
            f.write(result)
        print("[SUCCESS] Output saved to 'summary_output.txt'")
    except Exception as e:
        print(f"[ERROR] Failed to save output: {e}")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function"""
    
    print("="*70)
    print("GEMINI WEBPAGE ANALYSIS TOOL")
    print("="*70 + "\n")
    
    # Step 1: Select URL
    print("Available URLs:")
    for key, url in URLS.items():
        print(f"{key}. {url}")
    
    choice = input("\nSelect URL (1-3) or press Enter for default (1): ").strip()
    choice = int(choice) if choice.isdigit() and int(choice) in URLS else 1
    selected_url = URLS[choice]
    
    print(f"\n[SELECTED] {selected_url}\n")
    
    # Step 2: Fetch and clean webpage
    raw_html = fetch_webpage(selected_url)
    cleaned_content = clean_html(raw_html, selected_url)
    
    # Step 3: Configure Gemini
    if GEMINI_API_KEY == "AIzaSyCpNiV9dtKgULuFAxBXc_8fRbVSFfjgs8s":
        print("\n[ERROR] Please set your Gemini API key in the script!")
        print("Get your key from: https://aistudio.google.com/app/apikey")
        sys.exit(1)
    
    configure_gemini(GEMINI_API_KEY)
    
    # Step 4: Analyze with Gemini
    analysis_result = analyze_with_gemini(cleaned_content)
    
    # Step 5: Format and save output
    format_and_save_output(analysis_result)
    
    print("[COMPLETED] Analysis finished successfully!")


if __name__ == "__main__":
    main()