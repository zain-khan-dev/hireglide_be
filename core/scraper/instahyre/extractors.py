from playwright.async_api import Page


async def extract_job_section_by_id(page: Page, section_id: str) -> str:
    """
    Extracts content from a specific section by its ID.

    Args:
        page: The Playwright Page object.
        section_id: The ID of the section to extract.

    Returns:
        The inner HTML content of the section, or empty string if not found.
    """
    try:
        section = page.locator(f'div#{section_id}')
        if await section.count() > 0:
            return await section.inner_html()
        return ""
    except Exception:
        return ""


async def extract_recruiter_info(page: Page) -> dict:
    """
    Extracts recruiter information (name and designation).

    Args:
        page: The Playwright Page object.

    Returns:
        A dictionary containing recruiter name and designation.
    """
    try:
        # Extract recruiter name
        recruiter_name = await page.evaluate('''
            () => {
                const element = document.querySelector('span.rec-info span.rec-name');
                return element ? element.textContent.trim() : '';
            }
        ''')
        
        # Extract designation
        designation = await page.evaluate('''
            () => {
                const element = document.querySelector('span.designation');
                return element ? element.textContent.trim() : '';
            }
        ''')
        
        return {
            "recruiter_name": recruiter_name,
            "designation": designation
        }
    except Exception:
        return {
            "recruiter_name": "",
            "designation": ""
        }


async def extract_social_links(page: Page) -> list:
    """
    Extracts employer social media links from the employer-social div.

    Args:
        page: The Playwright Page object.

    Returns:
        A list of social media links.
    """
    try:
        # Use page.evaluate to extract all social links
        social_links = await page.evaluate('''
            () => {
                const socialDiv = document.querySelector('.employer-social');
                if (!socialDiv) return [];
                
                # Find all anchor tags within the social div
                const links = socialDiv.querySelectorAll('a');
                return Array.from(links).map(link => link.href).filter(href => href && href.trim() !== '');
            }
        ''')
        return social_links
    except Exception:
        return []


async def extract_job_links_from_page(page: Page) -> list[str]:
    """
    Extracts all unique job profile URLs from the current main job listing page view.

    This function looks for the anchor tag with the specific ID used for job links.

    Args:
        page: The Playwright Page object currently navigated to the job listings.

    Returns:
        A list of strings, where each string is the absolute URL of a job posting.
    """
    # Wait for the job listings to load dynamically before attempting extraction
    await page.wait_for_selector('a#employer-profile-opportunity')
    
    # Use page.evaluate() to run JavaScript for efficient bulk extraction
    job_links = await page.evaluate('''
        () => Array.from(document.querySelectorAll('a#employer-profile-opportunity'))
                   .map(link => link.href)
                   .filter(href => href && href.trim() !== '')
    ''')
    return job_links
