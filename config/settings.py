import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """
    Configuration settings for the application.
    Loads settings from environment variables with fallback defaults.
    """
    
    def __init__(self):
        # Database settings
        self.DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://user:password@localhost:5432/hireglide')
        self.REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
        
        # Security settings
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
        self.API_SECRET_KEY = os.getenv('API_SECRET_KEY', 'your-api-secret-key-here')
        
        # API settings
        self.API_BASE_URL = os.getenv('API_BASE_URL', 'https://api.example.com')
        self.API_TIMEOUT = int(os.getenv('API_TIMEOUT', '30'))
        
        # Scraping settings
        self.SCRAPING_TIMEOUT = int(os.getenv('SCRAPING_TIMEOUT', '60'))
        self.REQUEST_DELAY = int(os.getenv('REQUEST_DELAY', '1'))
        self.MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
        
        # Logging settings
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        self.LOG_FORMAT = os.getenv('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Wellfound-specific settings
        self.WELLFOUND_URL = os.getenv('WELLFOUND_URL', 'https://wellfound.com')
        self.WELLFOUND_GRAPHQL_URL = os.getenv('WELLFOUND_GRAPHQL_URL', 'https://wellfound.com/graphql')
        
        # Browser automation settings
        self.BROWSER_HEADLESS = os.getenv('BROWSER_HEADLESS', 'True').lower() == 'true'
        self.BROWSER_TIMEOUT = int(os.getenv('BROWSER_TIMEOUT', '30000'))  # 30 seconds
        self.PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', '60000'))  # 60 seconds
        
        # Output settings
        self.OUTPUT_DIR = os.getenv('OUTPUT_DIR', 'output')
        self.OUTPUT_FILE = os.getenv('OUTPUT_FILE', 'jobs.json')
        
        # Data retention settings
        self.DATA_RETENTION_DAYS = int(os.getenv('DATA_RETENTION_DAYS', '21'))
