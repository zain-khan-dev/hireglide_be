from typing import Dict, List, Optional
import logging
from config.settings import Settings
from .client import hireglide_db

class JobDAO:
    """
    Data Access Object for Job operations.
    Provides basic CRUD operations for job data.
    """
    
    def __init__(self):
        self.settings = Settings()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.collection = hireglide_db.get_collection('jobs')
        # Initialize database connection based on settings
    
    async def add_job(self, job_data: Dict) -> bool:
        """
        Add a new job to the database.
        
        Args:
            job_data (Dict): Job data to add
            
        Returns:
            bool: True if successful, False otherwise
        """
        self.collection.insert_one(job_data)
        pass
    
    async def get_job(self, job_id: str) -> Optional[Dict]:
        """
        Retrieve a job by its ID.
        
        Args:
            job_id (str): ID of the job to retrieve
            
        Returns:
            Optional[Dict]: Job data if found, None otherwise
        """
        self.collection.find_one({"_id": job_id})
        pass
    
    async def update_job(self, job_id: str, job_data: Dict) -> bool:
        """
        Update an existing job.
        
        Args:
            job_id (str): ID of the job to update
            job_data (Dict): Updated job data
            
        Returns:
            bool: True if successful, False otherwise
        """
        self.collection.update_one({"_id": job_id}, {"$set": job_data})
        pass
    
    async def remove_job(self, job_id: str) -> bool:
        """
        Remove a job by its ID.
        
        Args:
            job_id (str): ID of the job to remove
            
        Returns:
            bool: True if successful, False otherwise
        """
        self.collection.delete_one({"_id": job_id})
        pass
    
    async def get_all_jobs(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """
        Retrieve all jobs with optional pagination.
        
        Args:
            limit (int): Maximum number of jobs to return
            offset (int): Number of jobs to skip
            
        Returns:
            List[Dict]: List of job records
        """
        self.collection.find().skip(offset).limit(limit)
        pass
    
    async def delete_old_records(self, days: int = 21) -> int:
        """
        Delete records older than specified days to enforce retention policy.
        
        Args:
            days (int): Number of days to retain records
            
        Returns:
            int: Number of deleted records
        """
        self.logger.info(f"Deleted old records older than {days} days")
        self.collection.delete_many({"created_at": {"$lt": days}})
