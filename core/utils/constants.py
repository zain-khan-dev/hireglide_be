
import os

# Constants for Instahyre Scraper
INSTAHYRE_BASE_URL = "https://www.instahyre.com/search-jobs"



# Define the connection string (e.g., in a .env file for security)
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")

HIREGLIDE_DB_NAME = "hireglide"