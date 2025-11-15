import asyncio
import logging
from playwright.async_api import async_playwright, Page, Browser

from core.dao.jobs import JobDAO

from .extractors import (
    extract_job_section_by_id, 
    extract_recruiter_info, 
    extract_social_links, 
    extract_job_links_from_page
)
from .transformers import transform_raw_job_data
from .navigation import click_next_page_button, check_if_last_page
from .utils import get_random_proxy
from core.utils.constants import INSTAHYRE_BASE_URL


class InstahyreScraper:
    """
    Scraper for Instahyre job listings.
    """
    
    def __init__(self):
        self.job_dao = JobDAO()
        
        # Set up logging
        self.logger = logging.getLogger(f"InstahyreScraper")
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    async def scrape_specific_job(self, page: Page, job_url: str, max_retries: int = 3) -> dict:
        """
        Navigates to a specific job page URL and extracts all detailed information.

        Args:
            page: The Playwright Page object used for navigation and extraction.
            job_url: The URL of the specific job posting to scrape.
            max_retries: Maximum number of retry attempts for failed requests.

        Returns:
            A dictionary containing the extracted job details, including the job URL.
        """
        for attempt in range(max_retries):
            try:
                await page.goto(job_url, wait_until="networkidle")
                
                job_data = {"url": job_url}
                
                # 1. Extract main sections by ID
                section_ids = [
                    "floating-header", "employer-summary", "job-description", 
                    "why-us", "interview_process", "benefits", "tech_stack"
                ]
                
                for section_id in section_ids:
                    job_data[section_id] = await extract_job_section_by_id(page, section_id)
                
                # 2. Extract Recruiter Info
                recruiter_info = await extract_recruiter_info(page)
                job_data.update(recruiter_info)
                
                # 3. Extract Social Links
                job_data["social_links"] = await extract_social_links(page)
                self.logger.info(f"Successfully scraped job data from {job_url}")
                return job_data
            except Exception as e:
                if attempt == max_retries - 1:  # Last attempt
                    # Return minimal data with error information
                    return {"url": job_url, "error": str(e)}
                # Wait before retry with exponential backoff
                await asyncio.sleep(2 ** attempt)
        
        # This should not be reached, but included for completeness
        return {"url": job_url, "error": "Max retries exceeded"}

    async def scrape_main_pages(self, page: Page, max_pages: int = 10) -> set[str]:
        """
        Iterates through the main job listing pages, extracting all job links
        until the maximum page limit is reached or no more "next page" buttons exist.

        Args:
            page: The Playwright Page object currently navigated to the base URL.
            max_pages: The maximum number of pages to iterate through.

        Returns:
            A set of unique job posting URLs found across all iterated pages.
        """
        all_job_urls = set()
        
        for page_num in range(1, max_pages + 1):
            # 1. Extract Links from Current Page (using extract_job_links_from_page)
            current_page_links = await extract_job_links_from_page(page)
            
            # 2. Add extracted links to all_job_urls set
            all_job_urls.update(current_page_links)
            
            # 3. Check if last page or click next page
            if await check_if_last_page(page):
                # Stop if "The Wall" (last page) is reached
                break
                
            if not await click_next_page_button(page):
                # Stop if unable to click next page button
                break
            
        return all_job_urls

    async def scrape_job_listings(self):
        """
        Main method to scrape job listings for the specified location.
        """
        # Set up logging
        logger = self.logger
        
        # Initialize JobDAO for database operations
        job_dao = self.job_dao
        
        # Get URLs already in the database
        scraped_urls_in_db = set()
        
        async with async_playwright() as p:
            # 1. Setup Browser and Page with potential proxy
            proxy = await get_random_proxy()
            browser = await p.chromium.launch(headless=False, proxy=proxy)
            page = await browser.new_page()
            await page.goto(INSTAHYRE_BASE_URL, wait_until="domcontentloaded")

            # 2. Scrape All Job Links
            all_job_urls = await self.scrape_main_pages(page, max_pages=5)
            logger.info(f"Found {len(all_job_urls)} job URLs")
            
            # 3. 'The Wall' Check and Filtering
            new_job_urls = all_job_urls - scraped_urls_in_db
            
            if not new_job_urls:
                logger.info("All found jobs are already in the database. Stopping.")
                await browser.close()
                return

            logger.info(f"Found {len(new_job_urls)} new job URLs to process")
            
            # 4. Scrape Details for New Jobs
            scraped_job_details = []
            for idx, job_url in enumerate(new_job_urls):
                try:
                    logger.info(f"Processing job {idx + 1}/{len(new_job_urls)}: {job_url}")
                    
                    # Scrape specific job details
                    raw_job_data = await self.scrape_specific_job(page, job_url)
                # Transform the raw data
                    transformed_job_data = await transform_raw_job_data(raw_job_data)
                    
                    logger.info(f"Transformed job data info  {transformed_job_data}")


                    # Add to scraped details
                    scraped_job_details.append(transformed_job_data)
                    
                    # Insert into database
                    await job_dao.add_job(transformed_job_data)
                    
                    logger.info(f"Successfully processed and saved job: {transformed_job_data.get('job_title', 'Unknown')}")
                    
                    # Add delay between requests to avoid detection
                    await asyncio.sleep(1 + (idx % 3))  # Variable delay between 1-3 seconds
                    
                except Exception as e:
                    logger.error(f"Error processing job {job_url}: {str(e)}")
                    continue

            await browser.close()
            
            logger.info(f"Scraping completed. Processed {len(scraped_job_details)} new jobs.")


async def main():
    """
    The main execution flow for the Instahyre job scraper.
    """
    scraper = InstahyreScraper()
    await scraper.scrape_job_listings()


if __name__ == "__main__":
    asyncio.run(main())
