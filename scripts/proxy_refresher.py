import requests
import re
import json
from bs4 import BeautifulSoup
import os
import sys
import asyncio
from playwright.async_api import async_playwright
import socket
import subprocess

# Add the project root to the Python path so we can import from core
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def fetch_from_proxyscrape():
    """
    Fetch proxies from ProxyScrape API
    Returns list of proxies in IP:PORT format
    """
    print("Fetching proxies from ProxyScrape API...")
    
    try:
        # Fetch HTTP proxies
        http_url = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text"
        http_response = requests.get(http_url)
        
        # Fetch SOCKS4 proxies
        socks4_url = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text&type=socks4"
        socks4_response = requests.get(socks4_url)
        
        # Fetch SOCKS5 proxies
        socks5_url = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text&type=socks5"
        socks5_response = requests.get(socks5_url)
        
        proxies = []
        
        # Process HTTP proxies
        if http_response.status_code == 200:
            for line in http_response.text.strip().split('\n'):
                line = line.strip()
                if line:
                    # Remove protocol prefix (http://, https://, socks4://, socks5://)
                    if '://' in line:
                        ip_port = line.split('://', 1)[1]  # Split only on the first occurrence
                    else:
                        ip_port = line
                    proxies.append(ip_port)
            
            print(f"Retrieved {len([p for p in http_response.text.strip().split('\\n') if p and 'http' in p])} HTTP proxies from ProxyScrape")
        
        # Process SOCKS4 proxies
        if socks4_response.status_code == 200:
            for line in socks4_response.text.strip().split('\n'):
                line = line.strip()
                if line:
                    # Remove protocol prefix
                    if '://' in line:
                        ip_port = line.split('://', 1)[1]
                    else:
                        ip_port = line
                    proxies.append(ip_port)
            
            print(f"Retrieved {len([p for p in socks4_response.text.strip().split('\\n') if p and 'socks4' in p])} SOCKS4 proxies from ProxyScrape")
        
        # Process SOCKS5 proxies
        if socks5_response.status_code == 200:
            for line in socks5_response.text.strip().split('\n'):
                line = line.strip()
                if line:
                    # Remove protocol prefix
                    if '://' in line:
                        ip_port = line.split('://', 1)[1]
                    else:
                        ip_port = line
                    proxies.append(ip_port)
            
            print(f"Retrieved {len([p for p in socks5_response.text.strip().split('\\n') if p and 'socks5' in p])} SOCKS5 proxies from ProxyScrape")
        
        print(f"Total retrieved from ProxyScrape: {len(proxies)} proxies")
        return proxies
    except Exception as e:
        print(f"Error fetching from ProxyScrape: {str(e)}")
        return []


def fetch_from_spys_me():
    """
    Fetch proxies from spys.me using regex
    Returns list of proxies in IP:PORT format
    """
    print("Fetching proxies from spys.me...")
    
    try:
        url = "https://spys.me/proxy.txt"
        response = requests.get(url)
        
        if response.status_code == 200:
            # Use the same regex as in the original script
            regex = r"[0-9]+(?:\.[0-9]+){3}:[0-9]+"
            matches = re.findall(regex, response.text)
            
            print(f"Retrieved {len(matches)} proxies from spys.me")
            return matches
        else:
            print(f"Failed to fetch from spys.me. Status code: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching from spys.me: {str(e)}")
        return []


def fetch_from_free_proxy_list():
    """
    Fetch proxies from free-proxy-list.net
    Returns list of proxies in IP:PORT format
    """
    print("Fetching proxies from free-proxy-list.net...")
    
    try:
        url = "https://free-proxy-list.net/"
        response = requests.get(url)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            td_elements = soup.select('.fpl-list .table tbody tr td')
            
            ips = []
            ports = []
            
            # Process every 8 elements (the table has 8 columns)
            for j in range(0, len(td_elements), 8):
                if j + 1 < len(td_elements):  # Ensure we have both IP and port
                    ips.append(td_elements[j].text.strip())
                    ports.append(td_elements[j + 1].text.strip())
            
            # Combine IPs and ports
            proxies = []
            for ip, port in zip(ips, ports):
                if ip and port:  # Only add if both IP and port exist
                    proxy = f"{ip}:{port}"
                    proxies.append(proxy)
            
            print(f"Retrieved {len(proxies)} proxies from free-proxy-list.net")
            return proxies
        else:
            print(f"Failed to fetch from free-proxy-list.net. Status code: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching from free-proxy-list.net: {str(e)}")
        return []


async def check_port_connectivity(proxy_ip, proxy_port, timeout=3):
    """
    Check if a proxy port is open using socket connection.
    
    Args:
        proxy_ip (str): Proxy IP address
        proxy_port (int): Proxy port number
        timeout (int): Connection timeout in seconds
        
    Returns:
        bool: True if port is open, False otherwise
    """
    print(f"  Checking connectivity to {proxy_ip}:{proxy_port}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((proxy_ip, int(proxy_port)))
        sock.close()
        
        if result == 0:
            print(f"    ✅ Port {proxy_port} is open")
            return True
        else:
            print(f"    ❌ Port {proxy_port} is closed or filtered")
            return False
    except Exception as e:
        print(f"    ❌ Socket connection error: {str(e)}")
        return False


async def determine_proxy_type(ip, port):
    """
    Determine the most likely proxy type for an IP:PORT combination.
    This is a basic heuristic based on common port ranges for different proxy types.
    """
    port = int(port)
    
    # SOCKS proxies commonly use these ports
    if port in [1080, 9050, 9150, 7070, 1081, 9080, 1090]:
        return "socks5"
    elif port in [1082, 1083, 1084, 1085, 1086, 1087, 1088, 1089]:
        return "socks4"
    # HTTP proxies commonly use these ports
    elif port in [80, 8080, 8081, 8082, 8083, 8084, 8085, 8086, 8087, 8088, 8089, 8118, 888, 3128, 800, 8008, 9090]:
        return "http"
    # HTTPS proxies commonly use these ports
    elif port in [443, 8443, 9999, 3128, 8000, 8080]:
        return "https"
    else:
        # For common ranges, use heuristics
        if 100 <= port <= 9999:
            # Most proxies in this range tend to be HTTP
            return "http"
        else:
            return "http"  # Default to HTTP


async def test_proxy_with_wellfound(proxy, timeout=30):
    """
    Test if a proxy can access wellfound.com using Playwright with stealth measures.
    First checks if the port is open, then uses the predicted proxy type instead of trying all protocols.
    
    Args:
        proxy (str): Proxy in IP:PORT format
        timeout (int): Timeout in seconds for the test
        
    Returns:
        bool: True if proxy can access wellfound.com, False otherwise
    """
    print(f"Testing proxy {proxy} for wellfound.com access...")
    
    if ':' not in proxy:
        print(f" ❌ Invalid proxy format: {proxy}")
        return False
    
    ip, port = proxy.split(':', 1)
    
    # First, check if the port is open
    if not await check_port_connectivity(ip, port):
        print(f" ❌ Port {port} is not open, skipping proxy test for {proxy}")
        return False
    
    # Determine the most likely proxy type based on the port number
    predicted_type = await determine_proxy_type(ip, port)
    print(f"  Predicted proxy type for port {port}: {predicted_type}")
    
    # First try the predicted protocol
    proxy_server = f"{predicted_type}://{proxy}"
    print(f"  Trying predicted protocol: {predicted_type}...")
    
    if await test_proxy_with_protocol(proxy_server, timeout):
        return True
    
    # If the predicted protocol fails, try other protocols in order of likelihood
    other_types = ["http", "https", "socks5", "socks4"]
    other_types.remove(predicted_type)  # Remove the one we already tried
    
    for proxy_type in other_types:
        proxy_server = f"{proxy_type}://{proxy}"
        print(f"  Trying {proxy_type} protocol...")
        
        if await test_proxy_with_protocol(proxy_server, timeout):
            return True
    
    # If we've tried all proxy types and none worked
    print(f"  ❌ All proxy protocols failed for {proxy}")
    return False


async def test_proxy_with_protocol(proxy_server, timeout=30):
    """
    Test if a proxy with a specific protocol can access wellfound.com using Playwright with stealth measures.
    
    Args:
        proxy_server (str): Proxy server URL in format protocol://IP:PORT
        timeout (int): Timeout in seconds for the test
        
    Returns:
        bool: True if proxy can access wellfound.com, False otherwise
    """
    try:
        async with async_playwright() as p:
            # Launch browser with proxy and enhanced stealth options
            browser = await p.chromium.launch(
                headless=True, # Use headless mode for faster execution
                proxy={
                    "server": proxy_server
                },
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--disable-extensions",
                    "--disable-plugins",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-default-apps",
                    "--disable-features=VizDisplayCompositor",
                    "--disable-ipc-flooding-protection",
                    "--disable-backgrounding-occluded-windows",
                    "--disable-renderer-backgrounding",
                    "--disable-background-timer-throttling",
                    "--disable-background-networking",
                    "--disable-ipc-flooding-protection",
                    "--disable-web-security",
                    "--disable-features=VizDisplayCompositor",
                    "--enable-features=NetworkService,NetworkServiceInProcess",
                    "--disable-features=TranslateUI",
                    "--accept-language=en-US,en",
                    "--disable-ipc-flooding-protection"
                ]
            )
            
            # Create a new context with realistic settings
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
                device_scale_factor=1,
                is_mobile=False,
                has_touch=False,
                java_script_enabled=True,
                bypass_csp=True,
                ignore_https_errors=True,
            )
            
            # Create a new page
            page = await context.new_page()
            
            # Add advanced stealth scripts to avoid detection
            await page.add_init_script("""
                // Remove webdriver property
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                // Set plugins to realistic values
                Object.defineProperty(navigator, 'plugins', {
                    get: () => {
                        const pluginArray = [
                            { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' },
                            { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' },
                            { name: 'Native Client', filename: 'internal-nacl-plugin', description: '' }
                        ];
                        pluginArray.length = 3;
                        return pluginArray;
                    },
                });
                
                // Set languages to realistic values
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en', 'de', 'fr'],
                });
                
                // Set hardwareConcurrency to a realistic value
                Object.defineProperty(navigator, 'hardwareConcurrency', {
                    get: () => 8,
                });
                
                // Set platform to realistic value
                Object.defineProperty(navigator, 'platform', {
                    get: () => 'Win32',
                });
                
                // Mask toString for plugins
                Object.defineProperty(navigator.plugins, 'toString', {
                    get: () => () => "[object PluginArray]",
                });
                
                // Override permissions
                const originalQuery = navigator.permissions.query;
                navigator.permissions.query = (parameters) => {
                    return parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters);
                };
                
                // Remove headless markers
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
                
                // Additional stealth measures
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
            """)
            
            try:
                # Navigate to Wellfound with a longer timeout
                await page.goto("https://wellfound.com", wait_until="domcontentloaded", timeout=timeout*1000)
                
                # Check if we successfully loaded the page
                title = await page.title()
                current_url = page.url
                content_length = len(await page.content())
                
                print(f"    Proxy {proxy_server} - Title: {title}, URL: {current_url}, Content length: {content_length}")
                
                # Verify we successfully accessed wellfound.com (not blocked/redirected)
                if "wellfound.com" in current_url.lower() and content_length > 1000:
                    print(f" ✅ Proxy {proxy_server} successfully accessed wellfound.com")
                    await browser.close()
                    return True
                else:
                    print(f"    ❌ Proxy {proxy_server} failed to access wellfound.com properly")
                    await browser.close()
                    return False
                    
            except Exception as nav_error:
                print(f"    ❌ Proxy {proxy_server} failed navigation: {str(nav_error)}")
                await browser.close()
                return False
                
    except Exception as e:
        print(f"    ❌ Error testing proxy {proxy_server}: {str(e)}")
        return False


async def test_all_proxies_for_wellfound(proxies, max_test_count=50):
    """
    Test all proxies for wellfound.com access.
    
    Args:
        proxies (list): List of proxy strings in IP:PORT format
        max_test_count (int): Maximum number of proxies to test (to avoid taking too long)
        
    Returns:
        list: List of working proxies that can access wellfound.com
    """
    print(f"Testing {min(len(proxies), max_test_count)} out of {len(proxies)} proxies for wellfound.com access...")
    
    working_proxies = []
    
    # Limit the number of proxies to test to avoid taking too long
    proxies_to_test = proxies[:max_test_count]
    
    for i, proxy in enumerate(proxies_to_test):
        print(f"\nTesting proxy {i+1}/{len(proxies_to_test)}: {proxy}")
        
        # Test the proxy with wellfound.com
        if await test_proxy_with_wellfound(proxy):
            working_proxies.append(proxy)
        
        # Small delay between tests to avoid overwhelming
        import time
        time.sleep(1)
    
    print(f"\nTest results: {len(working_proxies)} out of {len(proxies_to_test)} proxies work with wellfound.com")
    return working_proxies


def fetch_from_geonode():
    """
    Fetch proxies from geonode.com API
    Returns list of proxies in IP:PORT format
    """
    print("Fetching proxies from geonode.com API...")
    
    try:
        url = "https://proxylist.geonode.com/api/proxy-list?limit=500&page=1&sort_by=lastChecked&sort_type=desc"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            proxies = []
            
            if 'data' in data:
                for proxy_info in data['data']:
                    ip = proxy_info.get('ip')
                    port = proxy_info.get('port')
                    
                    if ip and port:
                        proxy = f"{ip}:{port}"
                        proxies.append(proxy)
            
            print(f"Retrieved {len(proxies)} proxies from geonode.com")
            return proxies
        else:
            print(f"Failed to fetch from geonode.com. Status code: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching from geonode.com: {str(e)}")
        return []


def combine_and_save_proxies(output_file="proxies.txt"):
    """
    Combine proxies from all sources, test them for wellfound.com access, and save to file
    """
    print("Starting proxy refresh process...")
    
    # Fetch proxies from all sources
    proxyscrape_proxies = fetch_from_proxyscrape()
    spysme_proxies = fetch_from_spys_me()
    freeproxy_proxies = fetch_from_free_proxy_list()
    geonode_proxies = fetch_from_geonode()
    
    # Prioritize API-sourced proxies first, then other sources
    all_proxies = proxyscrape_proxies + spysme_proxies + freeproxy_proxies + geonode_proxies
    
    # Remove duplicates while preserving order
    seen = set()
    unique_proxies = []
    for proxy in all_proxies:
        if proxy not in seen:
            seen.add(proxy)
            unique_proxies.append(proxy)
    
    print(f"\nTotal unique proxies before testing: {len(unique_proxies)}")
    
    # Test proxies for wellfound.com access
    working_proxies = asyncio.run(test_all_proxies_for_wellfound(unique_proxies))
    
    # Write only working proxies to file
    try:
        with open(output_file, 'w') as file:
            for proxy in working_proxies:
                file.write(proxy + '\n')
        
        print(f"\nSuccessfully saved {len(working_proxies)} working proxies to {output_file}")
        print(f"Proxy refresh completed with wellfound.com validation!")
        
        # Print first few working proxies as sample
        if working_proxies:
            print(f"Sample of working proxies: {working_proxies[:5]}")
        else:
            print("No working proxies found that can access wellfound.com")
        
        return working_proxies
        
    except Exception as e:
        print(f"Error writing to file: {str(e)}")
        return []


if __name__ == "__main__":
    combine_and_save_proxies()
