from dotenv import load_dotenv
load_dotenv()
from typing import Optional
from datetime import datetime, date
import time
import requests
import json
import urllib.request
import urllib.parse
import ssl
import os
from apify_client import ApifyClient
from pydantic_ai import Tool
from logger.core import get_logger

logger = get_logger(__name__)


def get_weather(location: str, celsius: Optional[bool] = False) -> str:
    """
    Get the current weather at the given location using the WeatherStack API.

    Args:
        location: The location (city name).
        celsius: Whether to return the temperature in Celsius (default is False, which returns Fahrenheit).

    Returns:
        A string describing the current weather at the location.
    """
    api_key = "your_api_key"  # Replace with your API key from https://weatherstack.com/
    units = "m" if celsius else "f"  # 'm' for Celsius, 'f' for Fahrenheit

    url = f"http://api.weatherstack.com/current?access_key={api_key}&query={location}&units={units}"

    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for HTTP errors

        data = response.json()

        if data.get("error"):  # Check if there's an error in the response
            return f"Error: {data['error'].get('info', 'Unable to fetch weather data.')}"

        weather = data["current"]["weather_descriptions"][0]
        temp = data["current"]["temperature"]
        temp_unit = "°C" if celsius else "°F"

        return f"The current weather in {location} is {weather} with a temperature of {temp} {temp_unit}."

    except requests.exceptions.RequestException as e:
        return f"Error fetching weather data: {str(e)}"

get_weather_tool = Tool(
    name="get_weather",
    description="Get the current weather at the given location using the WeatherStack API. Returns weather description and temperature.",
    function=get_weather
)

def get_time_in_timezone(location: str) -> str:
    """
    Fetches the current time for a given location using the World Time API.
    Args:
        location: The location for which to fetch the current time, formatted as 'Region/City'.
    Returns:
        str: A string indicating the current time in the specified location, or an error message if the request fails.
    Raises:
        requests.exceptions.RequestException: If there is an issue with the HTTP request.
    """
    url = f"http://worldtimeapi.org/api/timezone/{location}.json"

    try:
        response = requests.get(url)
        response.raise_for_status()

        data = response.json()
        current_time = data["datetime"]

        return f"The current time in {location} is {current_time}."

    except requests.exceptions.RequestException as e:
        return f"Error fetching time data: {str(e)}"

get_time_in_timezone_tool = Tool(
    name="get_time_in_timezone",
    description="Fetches the current time for a given location using the World Time API. Location should be formatted as 'Region/City' (e.g., 'America/New_York', 'Europe/London').",
    function=get_time_in_timezone
)

def search_google(query: str, location: Optional[str] = None, language: str = "en", country: str = "us", start: int = 0, num: int = 10) -> str:
    """
    Performs a Google search using Bright Data's SERP API and returns formatted results.
    Only returns organic search results without images.
    
    Args:
        query: The search query string
        location:  Location to localize search results (e.g. "Austin, Texas, United States") 
        language: Language code for results (default "en")
        country: Country code for results. MANDATORY.
        start: Starting offset for results (0-based). Use 0 for first page, 10 for second page, 20 for third page, etc.
        num: Number of results per page (1-100). Use 20-50 for comprehensive searches, 10 for standard searches.
        
    Returns:
        str: A markdown-formatted string containing only the organic search results
        
    Raises:
        Exception: If there is an error performing the search
        
    Examples:
        search_google("pizza")  # First 10 results
        search_google("pizza", start=10, num=10)  # Second page
        search_google("pizza", start=0, num=50)  # Comprehensive search
    """
    try:
        # Disable SSL verification
        ssl._create_default_https_context = ssl._create_unverified_context
        
        # Configure proxy with authentication
        proxy_url = 'http://brd-customer-hl_10d3d7a9-zone-serp_api2:7edm2leyjmgg@brd.superproxy.io:33335'
        
        # Build URL opener with proxy
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({
                'http': proxy_url,
                'https': proxy_url
            })
        )
        
        # Construct search URL with parameters
        search_url = f'https://www.google.{country}/search?q={urllib.parse.quote(query)}'
        if language:
            search_url += f'&hl={language}'
        if country:
            search_url += f'&gl={country}'
        if location:
            search_url += f'&location={urllib.parse.quote(location)}'
        
        # Add pagination parameters
        search_url += f'&start={start}&num={num}'
            
        # Add brd_json parameter for JSON response format
        search_url += '&brd_json=1'
            
        # Make request
        response = opener.open(search_url)
        response_data = response.read().decode('utf-8')
        
        try:
            # Try to parse as JSON
            data = json.loads(response_data)
        except json.JSONDecodeError:
            return "Error: Unable to parse search results"
            
        # Format results as markdown - only organic results
        markdown = "### Google Search Results\n\n"
        
        # Add organic results
        if "organic" in data:
            for result in data["organic"]:
                # Create a clean result dictionary without image fields
                clean_result = {
                    "title": result.get("title", "No title"),
                    "link": result.get("link", "#"),
                    "description": result.get("description", "No description available"),
                    "display_link": result.get("display_link", result.get("link", "#")),
                    "rank": result.get("rank"),
                    "global_rank": result.get("global_rank")
                }
                
                markdown += f"#### [{clean_result['title']}]({clean_result['link']})\n"
                markdown += f"**URL:** {clean_result['display_link']}\n"
                markdown += f"**Description:** {clean_result['description']}\n\n"
                
                # Add any extensions/missing terms
                if "extensions" in result:
                    for ext in result["extensions"]:
                        if ext.get("type") == "missing":
                            markdown += f"*Missing term: {ext.get('text', '')}*\n"
                
                markdown += "---\n\n"
                
        time.sleep(1)
        return markdown if "organic" in data else "No results found."
        
    except Exception as e:
        return f"Error performing Google search: {str(e)}"

search_google_tool = Tool(
    name="search_google",
    description="Performs a Google search using Bright Data's SERP API and returns formatted results. Only returns organic search results without images. Supports pagination via start and num parameters.",
    function=search_google
)

def format_search_results_to_markdown(search_results: dict) -> str:
    """Convert Tavily search results to markdown format
    
    Args:
        search_results (dict): The raw search results from Tavily API
        
    Returns:
        str: Formatted markdown string
    """
    markdown = "### Search Results\n\n"
    # Handle case where input is a string representation of dict
    if isinstance(search_results, str):
        import ast
        search_results = ast.literal_eval(search_results)
    
    if 'results' not in search_results:
        return "Error: Invalid search results format"
        
    for result in search_results['results']:
        # Add title with link
        markdown += f"#### [{result['title']}]({result['url']})\n\n"
        
        # Add content if available
        if result.get('content'):
            markdown += f"{result['content']}\n\n"
        
        # Add score if available
        if result.get('score'):
            markdown += f"*Relevance score: {result['score']}*\n\n"
        
        markdown += "---\n\n"  # Add separator between results
    return markdown.strip()

def read_webpage(query: str) -> str:
    """Read webpage content using Jina Reader API.
    
    Args:
        query: The URL of the webpage to read
        
    Returns:
        str: The extracted text content of the webpage if successful, 
             or an error message if the request fails
             
    Raises:
        requests.exceptions.RequestException: If there is an issue with the HTTP request
    """
    try:
        jina_url = f'https://r.jina.ai/{query}'
        headers = {
            'Authorization': 'Bearer jina_2973abd594684126b8d3ca2efb04408aKbPL-FF1UedPb5EUwdb5XXUWo8OF'
        }
        response = requests.get(jina_url, headers=headers)
        return response.text
    except Exception as e:
        return f"Error reading webpage: {str(e)}"

read_webpage_tool = Tool(
    name="read_webpage",
    description="Read webpage content using Jina Reader API. Extracts the text content from any webpage URL.",
    function=read_webpage
)

def scrape_google_news(
    query: str,
    max_items: Optional[int] = 100,
    country: Optional[str] = None,
    language: Optional[str] = None,
    start_date: Optional[str] = None
) -> str:
    """
    Scrape Google News articles using Apify's Google News Scraper actor.
    
    Args:
        query: The search query string for Google News
        max_items: Maximum number of articles to retrieve (minimum: 100, default: 100)
        country: Country code for localization (e.g., "us", "uk", "ca")
        language: Language code (e.g., "en", "es", "fr")
        start_date: Start date for filtering articles in YYYY-MM-DD format (e.g., "2025-12-01").
                    End date is always today. If not provided, no date filtering is applied.
        
    Returns:
        str: JSON-formatted string containing structured article data with fields:
             title, url, source, date, snippet, thumbnail, etc.
             
    Raises:
        Exception: If there is an error with the Apify API or missing API token
    """
    # Get API token from environment (check both APIFY_API_TOKEN and APIFY_API_KEY)
    apify_api_token = os.getenv("APIFY_API_TOKEN") or os.getenv("APIFY_API_KEY")
    if not apify_api_token:
        error_msg = "APIFY_API_TOKEN or APIFY_API_KEY environment variable is required. Please set it in your .env file."
        logger.error(error_msg)
        return json.dumps({"error": error_msg})
    
    try:
        # Initialize Apify client
        client = ApifyClient(apify_api_token)
        
        # Build input parameters
        # Apify actor requires maxItems >= 100, so enforce minimum
        effective_max_items = max(max_items or 100, 100)
        run_input = {
            "query": query,
            "maxItems": effective_max_items
        }
        
        # Add optional parameters if provided
        if country:
            run_input["country"] = country
        if language:
            run_input["language"] = language
        
        # Handle date range: start_date to today
        if start_date:
            # Validate and format start_date
            try:
                # Try to parse the date string
                if isinstance(start_date, str):
                    parsed_date = datetime.strptime(start_date, "%Y-%m-%d").date()
                elif isinstance(start_date, date):
                    parsed_date = start_date
                else:
                    raise ValueError("start_date must be a string in YYYY-MM-DD format or a date object")
                
                # Format as YYYY-MM-DD
                date_from = parsed_date.strftime("%Y-%m-%d")
                date_to = datetime.now().date().strftime("%Y-%m-%d")
                
                run_input["dateFrom"] = date_from
                run_input["dateTo"] = date_to
                
                logger.info(f"Filtering articles from {date_from} to {date_to}")
            except ValueError as e:
                error_msg = f"Invalid start_date format: {str(e)}. Expected YYYY-MM-DD format (e.g., '2025-12-01')."
                logger.error(error_msg)
                return json.dumps({"error": error_msg})
        
        logger.info(f"Starting Google News scrape for query: '{query}' with max_items={max_items}")
        
        # Run the actor (actor ID: 6vAxbA15R5J4uLKZ0)
        run = client.actor("6vAxbA15R5J4uLKZ0").call(run_input=run_input)
        
        logger.info(f"Apify actor run completed. Run ID: {run.get('id')}")
        
        # Get dataset items
        dataset = client.dataset(run["defaultDatasetId"])
        articles = []
        
        for item in dataset.iterate_items():
            articles.append(item)
        
        logger.info(f"Retrieved {len(articles)} articles from Google News")
        
        # Format results as JSON string
        result = {
            "query": query,
            "total_articles": len(articles),
            "articles": articles
        }
        
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error scraping Google News: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return json.dumps({"error": error_msg})

scrape_google_news_tool = Tool(
    name="scrape_google_news",
    description=(
        "Scrape Google News articles using Apify's Google News Scraper. "
        "Returns structured JSON data with article details including title, url, source, date, snippet, and thumbnail. "
        "Supports filtering by country, language, and date range. "
        "Use start_date parameter (YYYY-MM-DD format) to filter articles from a specific date to today."
    ),
    function=scrape_google_news
)

