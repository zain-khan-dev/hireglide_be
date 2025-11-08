import os
from dotenv import load_dotenv

load_dotenv()

# Wellfound URL configuration
WELLFOUND_URL = os.getenv('WELLFOUND_URL', 'https://wellfound.com/location/bangalore-urban')

# Playwright configuration
BROWSER_HEADLESS = os.getenv('BROWSER_HEADLESS', 'True').lower() == 'true'
BROWSER_TIMEOUT = int(os.getenv('BROWSER_TIMEOUT', '30000'))  # 30 seconds
PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', '60000'))  # 60 seconds

# Scraping configuration
RESULTS_LIST_SELECTOR = 'div.styles_resultsList__Q46cW'
JOB_ITEM_SELECTOR = 'div[data-job-id]'  # Common selector for job items
WAIT_FOR_SELECTOR_TIMEOUT = int(os.getenv('WAIT_FOR_SELECTOR_TIMEOUT', '10000'))  # 10 seconds

# Output configuration
OUTPUT_DIR = os.getenv('OUTPUT_DIR', 'output')
OUTPUT_FILE = os.getenv('OUTPUT_FILE', 'jobs.json')
