import json
import csv
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
import re
from urllib.parse import urlparse
import hashlib
import asyncio
from dataclasses import dataclass, asdict
import xml.etree.ElementTree as ET


class DataUtils:
    """
    Utility class for data processing, validation, and transformation operations.
    Provides common functions for handling data in various formats.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def validate_email(self, email: str) -> bool:
        """
        Validate email format using regex.
        
        Args:
            email (str): Email address to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def validate_url(self, url: str) -> bool:
        """
        Validate URL format.
        
        Args:
            url (str): URL to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def sanitize_string(self, text: str, max_length: int = None) -> str:
        """
        Sanitize string by removing potentially harmful characters.
        
        Args:
            text (str): Text to sanitize
            max_length (int): Maximum length of the string
            
        Returns:
            str: Sanitized string
        """
        if not text:
            return ""
        
        # Remove HTML tags
        clean_text = re.sub(r'<[^>]*>', '', text)
        
        # Remove potentially harmful characters
        clean_text = re.sub(r'[<>"\']', '', clean_text)
        
        # Truncate if needed
        if max_length and len(clean_text) > max_length:
            clean_text = clean_text[:max_length]
        
        return clean_text.strip()
    
    def extract_numbers(self, text: str) -> List[int]:
        """
        Extract all numbers from a text string.
        
        Args:
            text (str): Text to extract numbers from
            
        Returns:
            List[int]: List of extracted numbers
        """
        numbers = re.findall(r'\d+', text)
        return [int(num) for num in numbers]
    
    def calculate_hash(self, data: str) -> str:
        """
        Calculate SHA-256 hash of data.
        
        Args:
            data (str): Data to hash
            
        Returns:
            str: SHA-256 hash
        """
        return hashlib.sha256(data.encode()).hexdigest()
    
    def json_to_csv(self, json_data: List[Dict], csv_path: str) -> bool:
        """
        Convert JSON data to CSV format.
        
        Args:
            json_data (List[Dict]): JSON data to convert
            csv_path (str): Path to save CSV file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not json_data:
                return False
            
            with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = json_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for row in json_data:
                    writer.writerow(row)
            
            return True
        except Exception as e:
            self.logger.error(f"Error converting JSON to CSV: {str(e)}")
            return False
    
    def csv_to_json(self, csv_path: str) -> List[Dict]:
        """
        Convert CSV data to JSON format.
        
        Args:
            csv_path (str): Path to CSV file
            
        Returns:
            List[Dict]: JSON data
        """
        try:
            with open(csv_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                return [row for row in reader]
        except Exception as e:
            self.logger.error(f"Error converting CSV to JSON: {str(e)}")
            return []
    
    def merge_dicts(self, base_dict: Dict, update_dict: Dict, overwrite: bool = True) -> Dict:
        """
        Recursively merge two dictionaries.
        
        Args:
            base_dict (Dict): Base dictionary
            update_dict (Dict): Dictionary to merge in
            overwrite (bool): Whether to overwrite existing keys
            
        Returns:
            Dict: Merged dictionary
        """
        result = base_dict.copy()
        
        for key, value in update_dict.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.merge_dicts(result[key], value, overwrite)
            elif overwrite or key not in result:
                result[key] = value
        
        return result
    
    def flatten_dict(self, d: Dict, parent_key: str = '', sep: str = '.') -> Dict:
        """
        Flatten a nested dictionary.
        
        Args:
            d (Dict): Dictionary to flatten
            parent_key (str): Parent key for nested items
            sep (str): Separator for nested keys
            
        Returns:
            Dict: Flattened dictionary
        """
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self.flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)
    
    def unflatten_dict(self, d: Dict, sep: str = '.') -> Dict:
        """
        Unflatten a dictionary that was flattened with flatten_dict.
        
        Args:
            d (Dict): Flattened dictionary
            sep (str): Separator used in flattening
            
        Returns:
            Dict: Unflattened dictionary
        """
        result = {}
        for key, value in d.items():
            keys = key.split(sep)
            current = result
            for k in keys[:-1]:
                if k not in current:
                    current[k] = {}
                current = current[k]
            current[keys[-1]] = value
        return result
    
    def validate_json(self, json_string: str) -> tuple[bool, Optional[str]]:
        """
        Validate if a string is valid JSON.
        
        Args:
            json_string (str): String to validate
            
        Returns:
            tuple[bool, Optional[str]]: (is_valid, error_message)
        """
        try:
            json.loads(json_string)
            return True, None
        except json.JSONDecodeError as e:
            return False, str(e)
    
    def deep_copy_dict(self, d: Dict) -> Dict:
        """
        Create a deep copy of a dictionary.
        
        Args:
            d (Dict): Dictionary to copy
            
        Returns:
            Dict: Deep copy of the dictionary
        """
        return json.loads(json.dumps(d))
    
    def filter_dict_by_keys(self, d: Dict, keys: List[str]) -> Dict:
        """
        Filter a dictionary to only include specified keys.
        
        Args:
            d (Dict): Dictionary to filter
            keys (List[str]): Keys to include
            
        Returns:
            Dict: Filtered dictionary
        """
        return {k: v for k, v in d.items() if k in keys}
    
    def normalize_text(self, text: str) -> str:
        """
        Normalize text by converting to lowercase and removing extra whitespace.
        
        Args:
            text (str): Text to normalize
            
        Returns:
            str: Normalized text
        """
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.lower().strip())
    
    def extract_dates(self, text: str) -> List[str]:
        """
        Extract dates from text in various formats.
        
        Args:
            text (str): Text to extract dates from
            
        Returns:
            List[str]: List of extracted dates
        """
        # Pattern for various date formats: MM/DD/YYYY, DD/MM/YYYY, YYYY-MM-DD, etc.
        date_patterns = [
            r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY or DD/MM/YYYY
            r'\b\d{4}-\d{1,2}-\d{1,2}\b',  # YYYY-MM-DD
            r'\b\d{1,2}-\d{1,2}-\d{4}\b',  # MM-DD-YYYY or DD-MM-YYYY
            r'\b\d{1,2}\.\d{1,2}\.\d{4}\b',  # MM.DD.YYYY or DD.MM.YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            dates.extend(matches)
        
        return dates
    
    def format_compensation(self, compensation: str) -> Dict[str, Any]:
        """
        Format compensation data into a structured format.
        
        Args:
            compensation (str): Raw compensation string
            
        Returns:
            Dict[str, Any]: Structured compensation data
        """
        if not compensation:
            return {
                "raw": "",
                "min": None,
                "max": None,
                "currency": None,
                "type": None
            }
        
        # Extract numbers (salaries)
        numbers = self.extract_numbers(compensation)
        
        # Determine currency (simple approach)
        currency = None
        if '$' in compensation:
            currency = 'USD'
        elif '€' in compensation:
            currency = 'EUR'
        elif '£' in compensation:
            currency = 'GBP'
        elif '₹' in compensation:
            currency = 'INR'
        
        # Determine compensation type
        comp_type = 'salary'
        if 'equity' in compensation.lower() or 'stock' in compensation.lower():
            comp_type = 'salary + equity'
        elif 'contract' in compensation.lower():
            comp_type = 'contract'
        
        result = {
            "raw": compensation,
            "min": min(numbers) if numbers else None,
            "max": max(numbers) if numbers else None,
            "currency": currency,
            "type": comp_type
        }
        
        return result
    
    def clean_job_description(self, description: str) -> str:
        """
        Clean and standardize job description text.
        
        Args:
            description (str): Raw job description
            
        Returns:
            str: Cleaned job description
        """
        if not description:
            return ""
        
        # Remove excessive whitespace
        cleaned = re.sub(r'\s+', ' ', description)
        
        # Remove common boilerplate text
        boilerplate_patterns = [
            r'Please no third party candidates.*',
            r'No third parties please.*',
            r'This is not a third party opportunity.*',
            r'Please submit your resume.*',
            r'Must be authorized to work in the US.*',
            r'Visa sponsorship not available.*',
        ]
        
        for pattern in boilerplate_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
        
        # Remove extra whitespace again after boilerplate removal
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned
    
    def extract_skills_from_description(self, description: str) -> List[str]:
        """
        Extract potential skills from job description.
        Note: This is a basic implementation; a more sophisticated approach
        would use NLP or a skills database.
        
        Args:
            description (str): Job description
            
        Returns:
            List[str]: List of potential skills
        """
        if not description:
            return []
        
        # Common skills keywords (simplified list)
        skills_keywords = [
            'python', 'javascript', 'java', 'react', 'angular', 'vue', 'node.js', 'sql',
            'mongodb', 'postgresql', 'mysql', 'aws', 'docker', 'kubernetes', 'git',
            'html', 'css', 'api', 'rest', 'graphql', 'agile', 'scrum', 'devops',
            'machine learning', 'data science', 'ai', 'tensorflow', 'pytorch',
            'react native', 'ios', 'android', 'swift', 'kotlin', 'c++', 'c#',
            'typescript', 'express', 'django', 'flask', 'spring', 'hibernate'
        ]
        
        description_lower = description.lower()
        found_skills = []
        
        for skill in skills_keywords:
            if skill in description_lower:
                found_skills.append(skill.title())
        
        # Remove duplicates while preserving order
        unique_skills = []
        for skill in found_skills:
            if skill not in unique_skills:
                unique_skills.append(skill)
        
        return unique_skills
    
    async def batch_process(self, items: List[Any], processor_func, batch_size: int = 10) -> List[Any]:
        """
        Process a list of items in batches asynchronously.
        
        Args:
            items (List[Any]): Items to process
            processor_func: Function to process each item
            batch_size (int): Size of each batch
            
        Returns:
            List[Any]: Processed items
        """
        results = []
        
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            batch_tasks = [processor_func(item) for item in batch]
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            for result in batch_results:
                if isinstance(result, Exception):
                    self.logger.error(f"Error processing item: {str(result)}")
                else:
                    results.append(result)
        
        return results
