import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def scrape_website(self, url: str) -> Dict:
        """
        Scrape comprehensive data from competitor website
        Returns structured data for AI analysis
        """
        try:
            # Validate and normalize URL
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            logger.info(f"Scraping: {url}")
            
            # Fetch main page
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract structured data
            data = {
                'url': url,
                'domain': urlparse(url).netloc,
                'title': self._extract_title(soup),
                'meta_description': self._extract_meta_description(soup),
                'headings': self._extract_headings(soup),
                'main_content': self._extract_main_content(soup),
                'cta_buttons': self._extract_cta_buttons(soup),
                'pricing_indicators': self._extract_pricing_indicators(soup),
                'features': self._extract_features(soup),
                'navigation': self._extract_navigation(soup),
                'contact_info': self._extract_contact_info(soup),
                'social_links': self._extract_social_links(soup),
                'technology_stack': self._detect_technology_stack(soup, response.headers),
                'page_structure': self._analyze_page_structure(soup)
            }
            
            return data
            
        except requests.RequestException as e:
            logger.error(f"Request failed for {url}: {str(e)}")
            return {'error': f'Failed to fetch website: {str(e)}'}
        except Exception as e:
            logger.error(f"Scraping failed for {url}: {str(e)}")
            return {'error': f'Scraping error: {str(e)}'}
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else ''
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        return meta_desc.get('content', '').strip() if meta_desc else ''
    
    def _extract_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all headings by level"""
        headings = {}
        for level in range(1, 7):
            tag = f'h{level}'
            headings[tag] = [h.get_text().strip() for h in soup.find_all(tag)]
        return headings
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main textual content"""
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text from main content areas
        main_selectors = ['main', '[role="main"]', '.main-content', '#main', '.content']
        main_content = ""
        
        for selector in main_selectors:
            main_elem = soup.select_one(selector)
            if main_elem:
                main_content = main_elem.get_text()
                break
        
        # Fallback to body content
        if not main_content:
            main_content = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in main_content.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        main_content = ' '.join(chunk for chunk in chunks if chunk)
        
        # Limit content length for API efficiency
        return main_content[:5000] if len(main_content) > 5000 else main_content
    
    def _extract_cta_buttons(self, soup: BeautifulSoup) -> List[str]:
        """Extract call-to-action button text"""
        cta_patterns = [
            'button', 'btn', '.cta', '[role="button"]',
            'a[href*="signup"]', 'a[href*="register"]', 'a[href*="trial"]',
            'a[href*="demo"]', 'a[href*="contact"]', 'a[href*="buy"]'
        ]
        
        ctas = []
        for pattern in cta_patterns:
            elements = soup.select(pattern)
            for elem in elements:
                text = elem.get_text().strip()
                if text and len(text) < 50:  # Reasonable CTA length
                    ctas.append(text)
        
        return list(set(ctas))[:10]  # Limit and deduplicate
    
    def _extract_pricing_indicators(self, soup: BeautifulSoup) -> List[str]:
        """Extract pricing-related text"""
        pricing_patterns = [
            r'\$\d+(?:,\d{3})*(?:\.\d{2})?',  # Dollar amounts
            r'€\d+(?:,\d{3})*(?:\.\d{2})?',   # Euro amounts
            r'£\d+(?:,\d{3})*(?:\.\d{2})?',   # Pound amounts
            r'\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP)',
            r'(?:free|trial|demo|pricing|plans?|subscription)',
            r'(?:per\s+month|monthly|annually|yearly|/mo|/year)'
        ]
        
        text = soup.get_text().lower()
        pricing_info = []
        
        for pattern in pricing_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            pricing_info.extend(matches)
        
        return list(set(pricing_info))[:15]
    
    def _extract_features(self, soup: BeautifulSoup) -> List[str]:
        """Extract product features"""
        feature_selectors = [
            '.feature', '.features li', '.benefit', '.benefits li',
            '.service', '.services li', '.capability', '.capabilities li'
        ]
        
        features = []
        for selector in feature_selectors:
            elements = soup.select(selector)
            for elem in elements:
                text = elem.get_text().strip()
                if text and 10 < len(text) < 200:  # Reasonable feature length
                    features.append(text)
        
        return features[:20]  # Limit features
    
    def _extract_navigation(self, soup: BeautifulSoup) -> List[str]:
        """Extract main navigation items"""
        nav_selectors = ['nav a', '.navigation a', '.menu a', 'header a']
        nav_items = []
        
        for selector in nav_selectors:
            links = soup.select(selector)
            for link in links:
                text = link.get_text().strip()
                if text and len(text) < 30:
                    nav_items.append(text)
        
        return list(set(nav_items))[:15]
    
    def _extract_contact_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract contact information"""
        contact_info = {}
        
        # Email patterns
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, soup.get_text())
        if emails:
            contact_info['emails'] = emails[:3]
        
        # Phone patterns
        phone_pattern = r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
        phones = re.findall(phone_pattern, soup.get_text())
        if phones:
            contact_info['phones'] = phones[:3]
        
        return contact_info
    
    def _extract_social_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract social media links"""
        social_domains = [
            'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
            'youtube.com', 'tiktok.com', 'github.com'
        ]
        
        social_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            for domain in social_domains:
                if domain in href:
                    social_links.append(href)
                    break
        
        return list(set(social_links))
    
    def _detect_technology_stack(self, soup: BeautifulSoup, headers: Dict) -> Dict[str, List[str]]:
        """Detect technology stack indicators"""
        tech_stack = {
            'cms': [],
            'analytics': [],
            'frameworks': [],
            'servers': []
        }
        
        # Check meta tags for CMS
        generator = soup.find('meta', attrs={'name': 'generator'})
        if generator:
            tech_stack['cms'].append(generator.get('content', ''))
        
        # Check for common analytics
        scripts = soup.find_all('script')
        for script in scripts:
            script_content = str(script)
            if 'google-analytics' in script_content or 'gtag' in script_content:
                tech_stack['analytics'].append('Google Analytics')
            if 'facebook.net' in script_content:
                tech_stack['analytics'].append('Facebook Pixel')
        
        # Check server headers
        server = headers.get('Server', '')
        if server:
            tech_stack['servers'].append(server)
        
        return tech_stack
    
    def _analyze_page_structure(self, soup: BeautifulSoup) -> Dict:
        """Analyze page structure and layout"""
        return {
            'has_header': bool(soup.find('header')),
            'has_footer': bool(soup.find('footer')),
            'has_nav': bool(soup.find('nav')),
            'has_sidebar': bool(soup.find('aside') or soup.find('.sidebar')),
            'form_count': len(soup.find_all('form')),
            'image_count': len(soup.find_all('img')),
            'link_count': len(soup.find_all('a')),
            'total_words': len(soup.get_text().split())
        }