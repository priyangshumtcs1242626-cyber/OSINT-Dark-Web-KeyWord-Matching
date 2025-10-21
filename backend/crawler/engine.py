"""
Advanced web crawler with Tor, headless browser automation, and anti-detection
"""

import time
import random
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from io import BytesIO
from PIL import Image

from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from backend.config import settings
from backend.tor.controller import get_tor_controller
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


class CrawlerBrowser:
    """
    Headless browser for dark web crawling with Tor integration
    """
    
    def __init__(self, use_tor: bool = True, headless: bool = None):
        """
        Initialize crawler browser
        
        Args:
            use_tor: Use Tor proxy
            headless: Run in headless mode (None = use settings)
        """
        self.driver: Optional[webdriver.Firefox] = None
        self.use_tor = use_tor
        self.headless = headless if headless is not None else settings.HEADLESS_BROWSER
        self.page_load_timeout = settings.PAGE_LOAD_TIMEOUT
        self.tor_controller = get_tor_controller() if use_tor else None
        
    def start(self) -> bool:
        """
        Start the browser
        
        Returns:
            bool: True if started successfully
        """
        try:
            options = FirefoxOptions()
            
            if self.headless:
                options.add_argument('--headless')
            
            # Anti-detection settings
            options.set_preference('dom.webdriver.enabled', False)
            options.set_preference('useAutomationExtension', False)
            options.set_preference('general.useragent.override', self._get_user_agent())
            
            # Privacy settings
            options.set_preference('privacy.trackingprotection.enabled', True)
            options.set_preference('geo.enabled', False)
            options.set_preference('media.peerconnection.enabled', False)  # Disable WebRTC
            
            # Configure Tor proxy if enabled
            if self.use_tor:
                options.set_preference('network.proxy.type', 1)
                options.set_preference('network.proxy.socks', settings.TOR_SOCKS_HOST)
                options.set_preference('network.proxy.socks_port', settings.TOR_SOCKS_PORT)
                options.set_preference('network.proxy.socks_version', 5)
                options.set_preference('network.proxy.socks_remote_dns', True)
            
            # Performance settings
            options.set_preference('permissions.default.image', 2)  # Disable images for speed
            options.set_preference('javascript.enabled', True)  # Keep JS enabled for dynamic content
            
            self.driver = webdriver.Firefox(options=options)
            self.driver.set_page_load_timeout(self.page_load_timeout)
            
            logger.info(f"Browser started (Tor: {self.use_tor}, Headless: {self.headless})")
            
            # Verify Tor connection if enabled
            if self.use_tor:
                return self._verify_tor_connection()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            return False
    
    def stop(self):
        """Stop the browser"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser stopped")
            except Exception as e:
                logger.error(f"Error stopping browser: {e}")
            finally:
                self.driver = None
    
    def get(self, url: str, wait_time: int = 5) -> bool:
        """
        Navigate to URL
        
        Args:
            url: URL to navigate to
            wait_time: Time to wait for page load
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            time.sleep(wait_time)
            
            return True
            
        except TimeoutException:
            logger.warning(f"Timeout loading: {url}")
            return False
        except WebDriverException as e:
            logger.error(f"Error loading {url}: {e}")
            return False
    
    def get_page_source(self) -> str:
        """
        Get current page HTML source
        
        Returns:
            HTML source code
        """
        if self.driver:
            return self.driver.page_source
        return ""
    
    def get_page_text(self) -> str:
        """
        Get visible text from current page
        
        Returns:
            Visible text content
        """
        if self.driver:
            try:
                return self.driver.find_element(By.TAG_NAME, 'body').text
            except Exception as e:
                logger.error(f"Error getting page text: {e}")
                return ""
        return ""
    
    def take_screenshot(self, full_page: bool = True) -> Optional[bytes]:
        """
        Take screenshot of current page
        
        Args:
            full_page: Capture full page or just viewport
            
        Returns:
            Screenshot as bytes or None
        """
        try:
            if not self.driver:
                return None
            
            if full_page:
                # Get full page height
                original_size = self.driver.get_window_size()
                required_width = self.driver.execute_script('return document.body.parentNode.scrollWidth')
                required_height = self.driver.execute_script('return document.body.parentNode.scrollHeight')
                
                self.driver.set_window_size(required_width, required_height)
                screenshot = self.driver.get_screenshot_as_png()
                self.driver.set_window_size(original_size['width'], original_size['height'])
            else:
                screenshot = self.driver.get_screenshot_as_png()
            
            logger.info("Screenshot captured")
            return screenshot
            
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None
    
    def find_elements(self, selector: str, by: By = By.CSS_SELECTOR) -> List:
        """
        Find elements on page
        
        Args:
            selector: Element selector
            by: Selection method (CSS_SELECTOR, XPATH, etc.)
            
        Returns:
            List of elements
        """
        try:
            if self.driver:
                return self.driver.find_elements(by, selector)
            return []
        except Exception as e:
            logger.error(f"Error finding elements: {e}")
            return []
    
    def wait_for_element(self, selector: str, timeout: int = 10, by: By = By.CSS_SELECTOR):
        """
        Wait for element to be present
        
        Args:
            selector: Element selector
            timeout: Maximum wait time in seconds
            by: Selection method
            
        Returns:
            Element or None
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return element
        except TimeoutException:
            logger.warning(f"Element not found: {selector}")
            return None
    
    def detect_captcha(self) -> bool:
        """
        Detect if page contains CAPTCHA
        
        Returns:
            bool: True if CAPTCHA detected
        """
        captcha_indicators = [
            'captcha',
            'recaptcha',
            'hcaptcha',
            'challenge',
            'verification',
            'robot'
        ]
        
        page_source = self.get_page_source().lower()
        
        for indicator in captcha_indicators:
            if indicator in page_source:
                logger.warning(f"CAPTCHA detected: {indicator}")
                return True
        
        return False
    
    def detect_block_page(self) -> bool:
        """
        Detect if we've been blocked or rate-limited
        
        Returns:
            bool: True if blocked
        """
        block_indicators = [
            '403',
            'forbidden',
            'access denied',
            'blocked',
            'rate limit',
            'too many requests',
            'cloudflare'
        ]
        
        page_source = self.get_page_source().lower()
        page_title = self.driver.title.lower() if self.driver else ""
        
        for indicator in block_indicators:
            if indicator in page_source or indicator in page_title:
                logger.warning(f"Block page detected: {indicator}")
                return True
        
        return False
    
    def execute_script(self, script: str) -> Any:
        """
        Execute JavaScript in browser
        
        Args:
            script: JavaScript code
            
        Returns:
            Script result
        """
        if self.driver:
            return self.driver.execute_script(script)
        return None
    
    def scroll_to_bottom(self, pause_time: float = 0.5):
        """
        Scroll to bottom of page (useful for lazy-loaded content)
        
        Args:
            pause_time: Pause between scrolls
        """
        if not self.driver:
            return
        
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Scroll down
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time)
            
            # Calculate new height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                break
            
            last_height = new_height
    
    def _get_user_agent(self) -> str:
        """Get random user agent"""
        if settings.USER_AGENT_ROTATION:
            return get_tor_controller().get_random_user_agent()
        return 'Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/115.0'
    
    def _verify_tor_connection(self) -> bool:
        """Verify browser is using Tor"""
        try:
            self.get('https://check.torproject.org/', wait_time=10)
            page_text = self.get_page_text()
            
            if 'Congratulations' in page_text and 'Tor' in page_text:
                logger.info("Tor connection verified in browser")
                return True
            else:
                logger.error("Browser is NOT using Tor")
                return False
                
        except Exception as e:
            logger.error(f"Failed to verify Tor: {e}")
            return False
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


class DarkWebCrawler:
    """
    Main crawler for dark web sites
    """
    
    def __init__(self, target_url: str, use_tor: bool = True):
        """
        Initialize crawler
        
        Args:
            target_url: Target .onion or dark web URL
            use_tor: Use Tor network
        """
        self.target_url = target_url
        self.use_tor = use_tor
        self.browser: Optional[CrawlerBrowser] = None
        self.tor_controller = get_tor_controller() if use_tor else None
        
    def crawl(self, patterns: List[str] = None) -> Dict[str, Any]:
        """
        Execute crawl
        
        Args:
            patterns: List of patterns to search for
            
        Returns:
            Crawl results dictionary
        """
        result = {
            'success': False,
            'url': self.target_url,
            'timestamp': datetime.utcnow().isoformat(),
            'findings': [],
            'errors': []
        }
        
        try:
            # Start browser
            self.browser = CrawlerBrowser(use_tor=self.use_tor)
            if not self.browser.start():
                result['errors'].append("Failed to start browser")
                return result
            
            # Navigate to target
            if not self.browser.get(self.target_url):
                result['errors'].append("Failed to load target URL")
                return result
            
            # Check for blocks or CAPTCHAs
            if self.browser.detect_block_page():
                result['errors'].append("Blocked or rate-limited")
                # Renew Tor circuit and retry
                if self.use_tor:
                    self.tor_controller.renew_circuit(force=True)
                return result
            
            if self.browser.detect_captcha():
                result['errors'].append("CAPTCHA detected")
                # TODO: Integrate CAPTCHA solving service
                return result
            
            # Get page content
            page_html = self.browser.get_page_source()
            page_text = self.browser.get_page_text()
            
            # Search for patterns
            if patterns:
                from backend.crawler.pattern_matcher import match_patterns
                matches = match_patterns(page_text, patterns)
                result['findings'] = matches
            
            # Take screenshot if matches found
            if result['findings']:
                screenshot = self.browser.take_screenshot()
                result['screenshot'] = screenshot
                result['html'] = page_html
            
            result['success'] = True
            
        except Exception as e:
            logger.error(f"Crawl error: {e}", exc_info=True)
            result['errors'].append(str(e))
        
        finally:
            if self.browser:
                self.browser.stop()
            
            # Renew Tor circuit after crawl
            if self.use_tor and self.tor_controller:
                time.sleep(random.uniform(
                    settings.CRAWL_DELAY_MIN,
                    settings.CRAWL_DELAY_MAX
                ))
        
        return result
