import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime

from config.settings import Settings
from data.storage.database import DatabaseConnection
from core.utils.auth_utils import AuthUtils
from core.utils.data_utils import DataUtils


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers with common functionality.
    Provides foundational methods for authentication, data processing, and error handling.
    """
    
    def __init__(self, location: str = "india"):
        """
        Initialize the base scraper with location and configuration.
        
        Args:
            location (str): The target location for scraping (default: "india")
        """
        self.location = location
        self.settings = Settings()
        self.database = DatabaseConnection()
        self.auth_utils = AuthUtils()
        self.data_utils = DataUtils()
        self.session = None
        self.browser_driver = None
        
        # Set up logging
        self.logger = logging.getLogger(f"{self.__class__.__name__}[{location}]")
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    async def initialize_scraper(self):
        """
        Initialize scraper components including database connection,
        browser automation, and API client.
        """
        self.logger.info(f"Initializing scraper for location: {self.location}")
        
        # Initialize database connection
        await self.database.connect()
        
        # Initialize browser automation (for session establishment)
        await self._setup_browser_automation()
        
        # Initialize API client
        await self._setup_api_client()
        
        self.logger.info("Scraper initialized successfully")
    
    async def _setup_browser_automation(self):
        """
        Set up undetected browser for session establishment and authentication.
        This method should be overridden by specific scrapers if needed.
        """
        self.logger.info("Setting up browser automation...")
        # Implementation will be in specific scraper classes
        pass
    
    async def _setup_api_client(self):
        """
        Set up API client for making requests to the target service.
        This method should be overridden by specific scrapers.
        """
        self.logger.info("Setting up API client...")
        # Implementation will be in specific scraper classes
        pass
    
    async def authenticate_session(self):
        """
        Authenticate session using browser automation and extract necessary
        cookies and headers for API requests.
        This method should be overridden by specific scrapers.
        """
        self.logger.info("Authenticating session...")
        # Implementation will be in specific scraper classes
        pass
    
    async def scrape_job_listings(self):
        """
        Main method to scrape job listings for the specified location.
        This method should be overridden by specific scrapers.
        """
        self.logger.info(f"Starting job scraping for location: {self.location}")
        # Implementation will be in specific scraper classes
        pass
    
    def check_wall_condition(self, current_page_job_ids: set, all_seen_job_ids: set) -> bool:
        """
        Check for "The Wall" condition where all job IDs on current page 
        already exist in the database.
        
        Args:
            current_page_job_ids (set): Job IDs from current page
            all_seen_job_ids (set): All job IDs seen so far
            
        Returns:
            bool: True if "The Wall" condition is detected, False otherwise
        """
        if not current_page_job_ids or not all_seen_job_ids:
            return False
            
        # Check if all jobs on current page were already seen before
        return all(job_id in all_seen_job_ids for job_id in current_page_job_ids)
    
    async def cleanup_old_records(self):
        """
        Clean up records older than 21 days to enforce data retention policy.
        """
        self.logger.info("Starting cleanup of old records...")
        
        try:
            # Delete records older than 21 days
            delete_query = """
                DELETE FROM job_listings
                WHERE first_seen_at < NOW() - INTERVAL '21 days'
            """
            
            result = await self.database.execute(delete_query)
            deleted_count = result.rowcount
            
            self.logger.info(f"Cleaned up {deleted_count} records older than 21 days")
            return deleted_count
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")
            raise
    
    async def close_connections(self):
        """
        Close all connections and clean up resources.
        """
        self.logger.info("Closing connections...")
        
        if self.database:
            await self.database.disconnect()
        
        if self.browser_driver:
            self.browser_driver.quit()
        
        if self.session:
            await self.session.close()
        
        self.logger.info("Connections closed successfully")
    
    @abstractmethod
    async def extract_jobs_from_response(self, response: Any) -> List[Dict]:
        """
        Abstract method to extract job listings from API response.
        
        Args:
            response: Raw API response
            
        Returns:
            List[Dict]: List of job listings
        """
        pass
    
    @abstractmethod
    async def transform_job_data(self, raw_job_data: Dict) -> Dict:
        """
        Abstract method to transform raw job data into standardized format.
        
        Args:
            raw_job_data (Dict): Raw job data from API
            
        Returns:
            Dict: Transformed job data
        """
        pass
    
    async def upsert_job_record(self, job_data: Dict):
        """
        Upsert job record - insert if new, update if exists.
        
        Args:
            job_data (Dict): Transformed job data to upsert
        """
        try:
            # Check if record exists
            exists_query = "SELECT 1 FROM job_listings WHERE job_id = $1"
            exists_result = await self.database.fetch_one(exists_query, job_data["job_id"])
            
            if exists_result:
                # Update existing record
                update_query = """
                    UPDATE job_listings 
                    SET title = $1, company_name = $2, compensation = $3, 
                        description = $4, job_location = $5, last_updated_at = NOW()
                    WHERE job_id = $6
                """
                await self.database.execute(update_query, [
                    job_data.get("title"), 
                    job_data.get("company_name"), 
                    job_data.get("compensation"),
                    job_data.get("description"), 
                    job_data.get("job_location"), 
                    job_data["job_id"]
                ])
            else:
                # Insert new record
                insert_query = """
                    INSERT INTO job_listings 
                    (job_id, title, company_name, compensation, description, job_location, first_seen_at, last_updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, NOW(), NOW())
                """
                await self.database.execute(insert_query, [
                    job_data["job_id"], 
                    job_data.get("title"), 
                    job_data.get("company_name"), 
                    job_data.get("compensation"),
                    job_data.get("description"), 
                    job_data.get("job_location")
                ])
        except Exception as e:
            self.logger.error(f"Error upserting job record: {str(e)}")
            raise
