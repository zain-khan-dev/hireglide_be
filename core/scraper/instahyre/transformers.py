import asyncio
import re


async def transform_raw_job_data(raw_job_data: dict) -> dict:
    """
    Transforms raw scraped job data into a standardized format with structured data extraction.

    Args:
        raw_job_data: Raw job data from the scraper.

    Returns:
        A dictionary with standardized job data fields.
    """
    from bs4 import BeautifulSoup
    
    # Extract and structure the data into a standardized format
    transformed_data = {
        "url": raw_job_data.get("url", ""),
        "job_title": extract_job_title(raw_job_data.get("floating-header", "")),
        "company_name": extract_company_name(raw_job_data.get("floating-header", "")),
        "job_description": extract_job_description(raw_job_data.get("job-description", "")),
        "job_function": extract_job_function(raw_job_data.get("job-description", "")),
        "skills": extract_skills(raw_job_data.get("job-description", "")),
        "responsibilities": extract_responsibilities(raw_job_data.get("job-description", "")),
        "requirements": extract_requirements(raw_job_data.get("job-description", "")),
        "benefits": extract_benefits(raw_job_data.get("benefits", "")),
        "interview_process": extract_interview_process(raw_job_data.get("interview_process", "")),
        "tech_stack": extract_tech_stack(raw_job_data.get("tech_stack", "")),
        "why_join_us": extract_why_join_us(raw_job_data.get("why-us", "")),
        "company_description": extract_company_description(raw_job_data.get("employer-summary", "")),
        "recruiter_name": raw_job_data.get("recruiter_name", ""),
        "recruiter_designation": raw_job_data.get("designation", ""),
        "social_links": raw_job_data.get("social_links", []),
        "scraped_at": asyncio.get_event_loop().time()
    }
    
    return transformed_data


def extract_job_title(floating_header_html: str) -> str:
    """
    Extracts job title from the floating header HTML.

    Args:
        floating_header_html: HTML content of the floating header.

    Returns:
        The extracted job title.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(floating_header_html, 'html.parser')
        
        # Look for the job title in h1 with class 'overflow-wrap-anywhere'
        title_element = soup.find('h1', class_='overflow-wrap-anywhere')
        if not title_element:
            # Fallback to any h1, h2, or h3
            title_element = soup.find('h1') or soup.find('h2') or soup.find('h3')
        if title_element:
            return title_element.get_text().strip()
        
        # If no heading tags found, try to find any text that might be the title
        return soup.get_text().strip()[:200]  # Limit to first 200 chars
    except Exception:
        return ""


def extract_company_name(floating_header_html: str) -> str:
    """
    Extracts company name from the floating header HTML.

    Args:
        floating_header_html: HTML content of the floating header.

    Returns:
        The extracted company name.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(floating_header_html, 'html.parser')
        
        # Look for company name in h2 with class 'company-name'
        company_element = soup.find('h2', class_='company-name')
        if company_element:
            return company_element.get_text().strip()
        
        # If no specific class found, return first substantial text
        return soup.get_text().strip()[:200]  # Limit to first 200 chars
    except Exception:
        return ""


def extract_job_description(job_description_html: str) -> str:
    """
    Extracts the main job description text (excluding responsibilities and requirements).

    Args:
        job_description_html: HTML content of the job description.

    Returns:
        The extracted job description text.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(job_description_html, 'html.parser')
        
        # Find the main description content
        desc_paragraph = soup.find('div', class_='profile-content job-description')
        if desc_paragraph:
            p_tags = desc_paragraph.find_all('p')
            description_text = ""
            for p in p_tags:
                text = p.get_text().strip()
                if text and 'Responsibilities:' not in text and 'Requirements:' not in text:
                    # Stop when we hit responsibilities or requirements sections
                    if 'Responsibilities:' in text or 'Requirements:' in text:
                        break
                    if text not in ['\n', '', '<br>']:
                        description_text += text + " "
            return description_text.strip()
        
        # Fallback to getting all text
        return soup.get_text().strip()
    except Exception:
        return ""


def extract_job_function(job_description_html: str) -> str:
    """
    Extracts the job function from the job description HTML.

    Args:
        job_description_html: HTML content of the job description.

    Returns:
        The extracted job function.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(job_description_html, 'html.parser')
        
        # Look for the job function spans
        function_spans = soup.find_all('span')
        function_parts = []
        for span in function_spans:
            text = span.get_text().strip()
            if text and text not in ['→', '', 'Function:', '<strong>Function:</strong>']:
                function_parts.append(text)
        
        # Only take the first two meaningful parts (e.g., "Software Engineering", "Full-Stack Development")
        if len(function_parts) >= 2:
            return " → ".join(function_parts[:2])
        elif len(function_parts) == 1:
            return function_parts[0]
        
        return ""
    except Exception:
        return ""


def extract_skills(job_description_html: str) -> list:
    """
    Extracts skills/keywords from the job description HTML.

    Args:
        job_description_html: HTML content of the job description.

    Returns:
        A list of extracted skills.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(job_description_html, 'html.parser')
        
        # Look for skills container
        skills_container = soup.find('div', class_='skills-container')
        if skills_container:
            skills_list = skills_container.find('ul', class_='job-description-skills')
            if skills_list:
                return [li.get_text().strip() for li in skills_list.find_all('li')]
        
        return []
    except Exception:
        return []


def extract_responsibilities(job_description_html: str) -> list:
    """
    Extracts responsibilities from the job description HTML.

    Args:
        job_description_html: HTML content of the job description.

    Returns:
        A list of extracted responsibilities.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(job_description_html, 'html.parser')
        
        # Find all ul tags and check if they follow a 'Responsibilities:' heading
        ul_tags = soup.find_all('ul')
        for ul in ul_tags:
            # Check if this UL contains responsibilities
            prev_sibling = ul.find_previous_sibling('p')
            if prev_sibling and 'Responsibilities:' in prev_sibling.get_text():
                return [li.get_text().strip() for li in ul.find_all('li')]
        
        return []
    except Exception:
        return []


def extract_requirements(job_description_html: str) -> list:
    """
    Extracts requirements from the job description HTML.

    Args:
        job_description_html: HTML content of the job description.

    Returns:
        A list of extracted requirements.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(job_description_html, 'html.parser')
        
        # Find all ul tags and check if they follow a 'Requirements:' heading
        ul_tags = soup.find_all('ul')
        for ul in ul_tags:
            # Check if this UL contains requirements
            prev_sibling = ul.find_previous_sibling('p')
            if prev_sibling and 'Requirements:' in prev_sibling.get_text():
                return [li.get_text().strip() for li in ul.find_all('li')]
        
        return []
    except Exception:
        return []


def extract_benefits(benefits_html: str) -> list:
    """
    Extracts benefits from the benefits HTML.

    Args:
        benefits_html: HTML content of the benefits section.

    Returns:
        A list of extracted benefits.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(benefits_html, 'html.parser')
        
        # Look for benefit spans
        benefit_spans = soup.find_all('span')
        benefits = []
        for span in benefit_spans:
            text = span.get_text().strip()
            if text and '•' not in text and text != '':  # Skip the bullet separator and empty text
                benefits.append(text)
        
        return benefits
    except Exception:
        return []


def extract_interview_process(interview_process_html: str) -> str:
    """
    Extracts interview process from the interview process HTML.

    Args:
        interview_process_html: HTML content of the interview process section.

    Returns:
        The extracted interview process text.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(interview_process_html, 'html.parser')
        
        # Extract the main text content
        return soup.get_text().strip()
    except Exception:
        return ""


def extract_tech_stack(tech_stack_html: str) -> list:
    """
    Extracts tech stack from the tech stack HTML.

    Args:
        tech_stack_html: HTML content of the tech stack section.

    Returns:
        A list of extracted technologies.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(tech_stack_html, 'html.parser')
        
        # Look for tech stack list
        tech_list = soup.find('ul', class_='tags')
        if tech_list:
            return [li.get_text().strip() for li in tech_list.find_all('li')]
        
        return []
    except Exception:
        return []


def extract_why_join_us(why_us_html: str) -> str:
    """
    Extracts why join us content from the why us HTML.

    Args:
        why_us_html: HTML content of the why us section.

    Returns:
        The extracted why join us text.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(why_us_html, 'html.parser')
        
        # Get the main container and extract text directly to avoid nested paragraph duplication
        main_content = soup.find('div', class_='profile-content')
        if main_content:
            # Get text content directly, removing extra whitespace
            text = main_content.get_text(separator=' ', strip=True)
            # Clean up multiple spaces and newlines
            import re
            text = re.sub(r'\s+', ' ', text)
            return text
        
        # Fallback to getting all text if no specific container found
        return soup.get_text(separator=' ', strip=True)
    except Exception:
        return ""


def extract_company_description(employer_summary_html: str) -> str:
    """
    Extracts company description from the employer summary HTML.

    Args:
        employer_summary_html: HTML content of the employer summary.

    Returns:
        The extracted company description.
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(employer_summary_html, 'html.parser')
        
        # Get the main container and extract text directly to avoid nested paragraph duplication
        main_content = soup.find('div', class_='profile-content')
        if main_content:
            # Get text content directly, removing extra whitespace
            text = main_content.get_text(separator=' ', strip=True)
            # Clean up multiple spaces and newlines
            text = re.sub(r'\s+', ' ', text)
            return text
        
        # Fallback to getting all text if no specific container found
        return soup.get_text(separator=' ', strip=True)
    except Exception:
        return ""


async def check_duplicate_job(job_url: str, scraped_urls_in_db: set) -> bool:
    """
    Checks if a job URL already exists in the database.

    Args:
        job_url: The URL of the job to check.
        scraped_urls_in_db: Set of URLs already in the database.

    Returns:
        True if the job is a duplicate, False otherwise.
    """
    return job_url in scraped_urls_in_db
