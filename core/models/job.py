from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Numeric
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Job(Base):
    """
    Job entity model representing a job listing from Wellfound.
    """
    __tablename__ = "job_listings"

    # Primary key
    job_id = Column(String(32), primary_key=True, nullable=False)
    
    # Job details
    title = Column(String(255), nullable=False)
    company_name = Column(String(100), nullable=False)
    compensation = Column(String(50), nullable=True)  # Nullable as not all jobs have compensation
    description = Column(Text, nullable=False)
    job_location = Column(String(100), nullable=False)
    
    # Timestamps
    first_seen_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status
    is_active = Column(Boolean, default=True)  # Used for soft-deletion
    
    def __repr__(self):
        return f"<Job(job_id='{self.job_id}', title='{self.title}', company='{self.company_name}')>"
    
    def to_dict(self):
        """
        Convert the job model to a dictionary representation.
        
        Returns:
            dict: Dictionary representation of the job
        """
        return {
            "job_id": self.job_id,
            "title": self.title,
            "company_name": self.company_name,
            "compensation": self.compensation,
            "description": self.description,
            "job_location": self.job_location,
            "first_seen_at": self.first_seen_at.isoformat() if self.first_seen_at else None,
            "last_updated_at": self.last_updated_at.isoformat() if self.last_updated_at else None,
            "is_active": self.is_active
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        Create a Job instance from a dictionary.
        
        Args:
            data (dict): Dictionary containing job data
            
        Returns:
            Job: Job instance
        """
        return cls(
            job_id=data.get("job_id"),
            title=data.get("title"),
            company_name=data.get("company_name"),
            compensation=data.get("compensation"),
            description=data.get("description"),
            job_location=data.get("job_location"),
            first_seen_at=data.get("first_seen_at"),
            last_updated_at=data.get("last_updated_at"),
            is_active=data.get("is_active", True)
        )


class JobValidation:
    """
    Utility class for validating job data before creating Job instances.
    """
    
    @staticmethod
    def validate_job_data(data: dict) -> tuple[bool, list]:
        """
        Validate job data against required fields and constraints.
        
        Args:
            data (dict): Job data to validate
            
        Returns:
            tuple[bool, list]: (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields
        required_fields = ["job_id", "title", "company_name", "description", "job_location"]
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append(f"Missing required field: {field}")
        
        # Validate field lengths
        if "job_id" in data and data["job_id"] and len(data["job_id"]) > 32:
            errors.append("job_id exceeds maximum length of 32 characters")
        
        if "title" in data and data["title"] and len(data["title"]) > 255:
            errors.append("title exceeds maximum length of 255 characters")
        
        if "company_name" in data and data["company_name"] and len(data["company_name"]) > 100:
            errors.append("company_name exceeds maximum length of 100 characters")
        
        if "job_location" in data and data["job_location"] and len(data["job_location"]) > 100:
            errors.append("job_location exceeds maximum length of 100 characters")
        
        # Validate compensation length
        if "compensation" in data and data["compensation"] and len(data["compensation"]) > 50:
            errors.append("compensation exceeds maximum length of 50 characters")
        
        return len(errors) == 0, errors
