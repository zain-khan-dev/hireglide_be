import asyncio
import aiohttp
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import time
import json
import re
from urllib.parse import urljoin

from core.scraper.base_scraper import BaseScraper
from config.settings import Settings
from data.storage.database import DatabaseConnection
from core.utils.auth_utils import AuthUtils
from core.utils.data_utils import DataUtils


class WellfoundScraper(BaseScraper):
    """
    Wellfound-specific scraper implementation.
    Handles authentication, API requests, and data processing for Wellfound job listings.
    """
    
    def __init__(self, location: str = "india"):
        """
        Initialize the Wellfound scraper with location and configuration.
        
        Args:
            location (str): The target location for scraping (default: "india")
        """
        super().__init__(location)
        self.base_url = "https://wellfound.com"
        self.graphql_url = f"{self.base_url}/graphql"
        self.session = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:144.0) Gecko/20100101 Firefox/144.0",
            "content-type": "application/json",
            "x-requested-with": "XMLHttpRequest",
            "apollographql-client-name": "talent-web",
            "x-angellist-dd-client-referrer-resource": f"/location/{self.location}",
        }
        
    async def _setup_api_client(self):
        """
        Set up API client for making requests to Wellfound GraphQL API.
        """
        self.session = aiohttp.ClientSession(headers=self.headers)
        self.logger.info("API client set up successfully")
    
    async def _setup_browser_automation(self):
        """
        Set up undetected browser for session establishment and authentication.
        """
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            import undetected_chromedriver as uc
            
            self.logger.info("Setting up undetected browser...")
            
            # Configure Chrome options for undetected automation
            options = uc.ChromeOptions()
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # Initialize undetected Chrome driver
            self.browser_driver = uc.Chrome(options=options)
            
            # Execute script to hide webdriver property
            self.browser_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Navigate to Wellfound for the specified location
            url = f"{self.base_url}/location/{self.location}"
            self.browser_driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.browser_driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            self.logger.info("Browser automation set up successfully")
        except ImportError:
            self.logger.warning("Selenium or undetected-chromedriver not installed. Using API-only approach.")
        except Exception as e:
            self.logger.error(f"Error setting up browser automation: {str(e)}")
            raise
    
    async def authenticate_session(self):
        """
        Authenticate session using browser automation and extract necessary
        cookies and headers for API requests.
        """
        self.logger.info("Authenticating session for Wellfound...")
        
        try:
            if self.browser_driver:
                # Get cookies from browser session
                browser_cookies = self.browser_driver.get_cookies()
                
                # Extract critical anti-bot cookies
                session_cookies = {}
                for cookie in browser_cookies:
                    if cookie['name'] in ['cf_clearance', 'datadome']:
                        session_cookies[cookie['name']] = cookie['value']
                
                # Update headers with cookies
                if session_cookies:
                    cookie_header = "; ".join([f"{name}={value}" for name, value in session_cookies.items()])
                    self.headers['Cookie'] = cookie_header
                
                # Extract operationId by inspecting page source or network requests
                # This is a simplified approach - in practice, you'd need to find the actual operationId
                page_source = self.browser_driver.page_source
                operation_id_match = re.search(r'"operationId":\s*"([^"]+)"', page_source)
                if operation_id_match:
                    self.headers['x-apollo-operation-name'] = operation_id_match.group(1)
                
                self.logger.info("Session authenticated successfully")
            else:
                self.logger.warning("No browser driver available for authentication")
                
        except Exception as e:
            self.logger.error(f"Error during authentication: {str(e)}")
            raise
    
    async def scrape_job_listings(self):
        """
        Main method to scrape job listings from Wellfound for the specified location.
        """
        self.logger.info(f"Starting Wellfound job scraping for location: {self.location}")
        
        page_counter = 1
        all_seen_job_ids = set()
        wall_detected = False
        
        try:
            while not wall_detected:
                self.logger.info(f"Fetching page {page_counter} for location: {self.location}")
                
                # Fetch job listings for current page
                response = await self._fetch_jobs_page(page_counter)
                
                if response and response.get("status") == "SUCCESS":
                    # Extract job listings from GraphQL response
                    jobs = await self.extract_jobs_from_response(response["data"])
                    
                    # Process each job listing
                    current_page_job_ids = set()
                    for job in jobs:
                        job_id = job.get("id")
                        current_page_job_ids.add(job_id)
                        
                        # Transform job data to standardized format
                        transformed_job = await self.transform_job_data(job)
                        
                        # Upsert job record (insert if new, update if exists)
                        await self.upsert_job_record(transformed_job)
                    
                    # Check for "The Wall" condition
                    wall_detected = self.check_wall_condition(current_page_job_ids, all_seen_job_ids)
                    
                    # Update the set of all seen job IDs
                    all_seen_job_ids.update(current_page_job_ids)
                    
                    # Increment page counter for next iteration
                    page_counter += 1
                    
                    # Apply inter-request delay to respect rate limits (5 seconds as per requirements)
                    self.logger.info("Applying inter-request delay...")
                    await asyncio.sleep(5)
                    
                else:
                    # Handle API error
                    self.logger.error(f"API request failed for page {page_counter}")
                    break  # Stop scraping on API failure
            
            result = {
                "pages_scraped": page_counter - 1,
                "total_jobs_processed": len(all_seen_job_ids),
                "location": self.location
            }
            
            self.logger.info(f"Scraping completed: {result}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error during job scraping: {str(e)}")
            raise
    
    async def _fetch_jobs_page(self, page: int) -> Optional[Dict]:
        """
        Fetch a single page of job listings from Wellfound GraphQL API.
        
        Args:
            page (int): Page number to fetch
            
        Returns:
            Optional[Dict]: API response or None if failed
        """
        try:
            # Prepare GraphQL query for job listings
            graphql_query = {
                "operationName": "SeoLandingLocationSearchPage",
                "variables": {
                    "location": self.location,
                    "page": page
                },
                "extensions": {
                    "persistedQuery": {
                        "version": 1,
                        "sha256Hash": "tfe/bb8f50e641efd24b47a73a76cdf5332aaa5981810c3d09cd48454cf4cd5a5204"
                    }
                }
            }
            
            # Make request to GraphQL endpoint
            async with self.session.post(
                self.graphql_url,
                json=graphql_query,
                headers=self.headers
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return {"status": "SUCCESS", "data": data}
                else:
                    self.logger.error(f"API request failed with status {response.status}")
                    return {"status": "ERROR", "status_code": response.status}
                    
        except Exception as e:
            self.logger.error(f"Error fetching jobs page {page}: {str(e)}")
            return None
    
    async def extract_jobs_from_response(self, response: Any) -> List[Dict]:
        """
        Extract job listings from GraphQL API response.
        
        Args:
            response: Raw GraphQL API response
            
        Returns:
            List[Dict]: List of job listings
        """
        jobs = []
        
        try:
            # Navigate to the jobs data in the GraphQL response
            # This path may need to be adjusted based on the actual response structure
            if isinstance(response, dict):
                data = response.get("data", {})
                seo_landing = data.get("seoLandingLocationSearchPage", {})
                search_results = seo_landing.get("searchResults", {})
                startup_results = search_results.get("startupResults", [])
                
                for result in startup_results:
                    # Extract individual job listings from startup results
                    job_listings = result.get("jobListings", [])
                    for job in job_listings:
                        jobs.append(job)
            
            self.logger.info(f"Extracted {len(jobs)} jobs from response")
            return jobs
        except Exception as e:
            self.logger.error(f"Error extracting jobs from response: {str(e)}")
            return jobs
    
    async def transform_job_data(self, raw_job_data: Dict) -> Dict:
        """
        Transform raw job data into standardized format.
        
        Args:
            raw_job_data (Dict): Raw job data from API
            
        Returns:
            Dict: Transformed job data
        """
        try:
            transformed_job = {
                "job_id": str(raw_job_data.get("id", "")),
                "company_name": raw_job_data.get("startup", {}).get("name", ""),
                "title": raw_job_data.get("title", ""),
                "compensation": raw_job_data.get("compensation", {}).get("display", "") if raw_job_data.get("compensation") else "",
                "description": raw_job_data.get("description", ""),
                "job_location": raw_job_data.get("location", ""),
            }
            
            return transformed_job
        except Exception as e:
            self.logger.error(f"Error transforming job data: {str(e)}")
            # Return a minimal transformed job to avoid breaking the pipeline
            return {
                "job_id": str(raw_job_data.get("id", "")),
                "company_name": "",
                "title": "",
                "compensation": "",
                "description": "",
                "job_location": "",
            }
    
    async def run_scraper(self):
        """
        Main method to run the complete scraping process.
        """
        try:
            # Initialize scraper components
            await self.initialize_scraper()
            
            # Authenticate session
            await self.authenticate_session()
            
            # Scrape job listings
            result = await self.scrape_job_listings()
            
            # Clean up old records (enforce 21-day retention policy)
            await self.cleanup_old_records()
            
            return result
        finally:
            # Close all connections
            await self.close_connections()


# Example usage
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Wellfound Job Scraper")
    parser.add_argument("--location", type=str, default="india", help="Location to scrape jobs for (default: india)")
    args = parser.parse_args()
    
    scraper = WellfoundScraper(location=args.location)
    result = asyncio.run(scraper.run_scraper())
    print(f"Scraping completed: {result}")
