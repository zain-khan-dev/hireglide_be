from playwright.async_api import Page


async def click_next_page_button(page: Page) -> bool:
    """
    Clicks the next page button if it's available and enabled.

    Args:
        page: The Playwright Page object.

    Returns:
        True if the button was clicked, False otherwise.
    """
    try:
        next_button = page.locator('button[ng-click="nextPage()"]')
        
        if await next_button.count() == 0:
            return False
            
        if not await next_button.is_enabled():
            return False
            
        await next_button.click()
        # Wait for the new content to load
        await page.wait_for_load_state("networkidle")
        return True
    except Exception:
        return False


async def check_if_last_page(page: Page) -> bool:
    """
    Checks if the current page is the last page by looking for the next page button.

    Args:
        page: The Playwright Page object.

    Returns:
        True if it's the last page, False otherwise.
    """
    try:
        next_button = page.locator('button[ng-click="nextPage()"]')
        
        if await next_button.count() == 0:
            return True
            
        return not await next_button.is_enabled()
    except Exception:
        return True
