from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Location(Base):
    """
    Location entity model representing a geographical location for job listings.
    """
    __tablename__ = "locations"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Location details
    name = Column(String(100), nullable=False, unique=True)  # e.g., "india", "united-states"
    display_name = Column(String(100), nullable=False)  # e.g., "India", "United States"
    country_code = Column(String(10), nullable=True)  # ISO country code, e.g., "IN", "US"
    is_active = Column(Boolean, default=True)  # Whether this location is currently being scraped
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Location(id={self.id}, name='{self.name}', display_name='{self.display_name}')>"
    
    def to_dict(self):
        """
        Convert the location model to a dictionary representation.
        
        Returns:
            dict: Dictionary representation of the location
        """
        return {
            "id": self.id,
            "name": self.name,
            "display_name": self.display_name,
            "country_code": self.country_code,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        Create a Location instance from a dictionary.
        
        Args:
            data (dict): Dictionary containing location data
            
        Returns:
            Location: Location instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            display_name=data.get("display_name"),
            country_code=data.get("country_code"),
            is_active=data.get("is_active", True),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )


class LocationValidation:
    """
    Utility class for validating location data before creating Location instances.
    """
    
    @staticmethod
    def validate_location_data(data: dict) -> tuple[bool, list]:
        """
        Validate location data against required fields and constraints.
        
        Args:
            data (dict): Location data to validate
            
        Returns:
            tuple[bool, list]: (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields
        required_fields = ["name", "display_name"]
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append(f"Missing required field: {field}")
        
        # Validate field lengths
        if "name" in data and data["name"] and len(data["name"]) > 100:
            errors.append("name exceeds maximum length of 100 characters")
        
        if "display_name" in data and data["display_name"] and len(data["display_name"]) > 100:
            errors.append("display_name exceeds maximum length of 100 characters")
        
        if "country_code" in data and data["country_code"] and len(data["country_code"]) > 10:
            errors.append("country_code exceeds maximum length of 10 characters")
        
        # Validate country code format (if provided)
        if "country_code" in data and data["country_code"]:
            import re
            if not re.match(r'^[A-Z]{2}$', data["country_code"]):
                errors.append("country_code must be a 2-letter ISO country code (e.g., 'US', 'IN')")
        
        return len(errors) == 0, errors
