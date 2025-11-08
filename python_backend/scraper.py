from bs4 import BeautifulSoup
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def scrape(self, url, data_type='default', selectors=None):
        """Scrape website content using BeautifulSoup and Selenium"""
        try:
            # Try BeautifulSoup first for static content
            data = self._scrape_with_bs4(url, data_type, selectors)
            
            # If no content found, try Selenium for dynamic content
            if not data or self._is_dynamic_content_needed(data):
                data = self._scrape_with_selenium(url, data_type, selectors)
            
            return data
        except Exception as e:
            raise Exception(f"Scraping failed: {str(e)}")
    
    def _scrape_with_bs4(self, url, data_type, selectors):
        """Scrape with BeautifulSoup"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract data based on selectors or data type
            if selectors and isinstance(selectors, dict):
                return self._extract_with_selectors(soup, selectors)
            else:
                return self._extract_by_type(soup, data_type, url)
        except Exception as e:
            print(f"BeautifulSoup scraping failed: {str(e)}")
            return None
    
    def _scrape_with_selenium(self, url, data_type, selectors):
        """Scrape with Selenium for dynamic content"""
        driver = None
        try:
            # Setup Chrome options
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            # Initialize driver
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Wait for specific elements if needed
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except:
                pass
            
            # Get page source
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Extract data based on selectors or data type
            if selectors and isinstance(selectors, dict):
                return self._extract_with_selectors(soup, selectors)
            else:
                return self._extract_by_type(soup, data_type, url)
                
        except Exception as e:
            print(f"Selenium scraping failed: {str(e)}")
            return None
        finally:
            if driver:
                driver.quit()
    
    def _extract_with_selectors(self, soup, selectors):
        """Extract data using provided CSS selectors"""
        result = {}
        
        for key, selector in selectors.items():
            elements = soup.select(selector)
            if len(elements) == 1:
                result[key] = elements[0].get_text(strip=True)
            elif len(elements) > 1:
                result[key] = [el.get_text(strip=True) for el in elements]
            else:
                result[key] = None
        
        return result
    
    def _extract_by_type(self, soup, data_type, url):
        """Extract data based on predefined data types"""
        if data_type == 'articles':
            return self._extract_articles(soup)
        elif data_type == 'prices':
            return self._extract_prices(soup)
        elif data_type == 'reviews':
            return self._extract_reviews(soup)
        elif data_type == 'table':
            return self._extract_tables(soup)
        else:
            return self._extract_default(soup)
    
    def _extract_articles(self, soup):
        """Extract articles from page"""
        articles = []
        
        # Look for article elements
        article_elements = soup.find_all(['article', '.post', '.article'])
        if not article_elements:
            # Fallback to headings and content
            headings = soup.find_all(['h1', 'h2', 'h3'])
            for heading in headings[:10]:  # Limit to 10
                parent = heading.parent
                content = parent.find('p')
                articles.append({
                    'title': heading.get_text(strip=True),
                    'content': content.get_text(strip=True) if content else '',
                    'url': ''
                })
        else:
            for article in article_elements[:10]:  # Limit to 10
                title = article.find(['h1', 'h2', 'h3', '.title'])
                content = article.find('p')
                date = article.find(['time', '.date'])
                author = article.find(['.author', '.byline'])
                
                articles.append({
                    'title': title.get_text(strip=True) if title else '',
                    'content': content.get_text(strip=True) if content else '',
                    'date': date.get_text(strip=True) if date else '',
                    'author': author.get_text(strip=True) if author else ''
                })
        
        return {'articles': articles}
    
    def _extract_prices(self, soup):
        """Extract prices from page"""
        prices = []
        
        # Look for price elements
        price_elements = soup.find_all(class_=lambda x: x and ('price' in x.lower() or 'cost' in x.lower()))
        if not price_elements:
            price_elements = soup.find_all(attrs={'data-price': True})
        
        for element in price_elements[:20]:  # Limit to 20
            text = element.get_text(strip=True)
            data_price = element.get('data-price', '')
            
            prices.append({
                'text': text,
                'price': data_price or text
            })
        
        return {'prices': prices}
    
    def _extract_reviews(self, soup):
        """Extract reviews from page"""
        reviews = []
        
        # Look for review elements
        review_elements = soup.find_all(class_=lambda x: x and ('review' in x.lower() or 'testimonial' in x.lower()))
        
        for element in review_elements[:10]:  # Limit to 10
            title = element.find(['h3', 'h4', '.title'])
            content = element.find('p')
            author = element.find(class_=lambda x: x and ('author' in x.lower() or 'name' in x.lower()))
            rating = element.find(class_=lambda x: x and ('rating' in x.lower() or 'stars' in x.lower()))
            
            reviews.append({
                'title': title.get_text(strip=True) if title else '',
                'content': content.get_text(strip=True) if content else '',
                'author': author.get_text(strip=True) if author else '',
                'rating': rating.get_text(strip=True) if rating else ''
            })
        
        return {'reviews': reviews}
    
    def _extract_tables(self, soup):
        """Extract tables from page"""
        tables = []
        
        table_elements = soup.find_all('table')
        
        for table in table_elements[:5]:  # Limit to 5
            headers = []
            rows = []
            
            # Extract headers
            header_elements = table.find_all('th')
            if header_elements:
                headers = [th.get_text(strip=True) for th in header_elements]
            
            # Extract rows
            row_elements = table.find_all('tr')
            for row in row_elements:
                cell_elements = row.find_all(['td', 'th'])
                if cell_elements:
                    row_data = [cell.get_text(strip=True) for cell in cell_elements]
                    rows.append(row_data)
            
            if headers or rows:
                tables.append({
                    'headers': headers,
                    'rows': rows[:20]  # Limit rows
                })
        
        return {'tables': tables}
    
    def _extract_default(self, soup):
        """Default extraction"""
        return {
            'title': soup.title.get_text(strip=True) if soup.title else '',
            'description': '',
            'headings': [h.get_text(strip=True) for h in soup.find_all(['h1', 'h2', 'h3'])[:10]],
            'paragraphs': [p.get_text(strip=True) for p in soup.find_all('p')[:5]]
        }
    
    def _is_dynamic_content_needed(self, data):
        """Check if dynamic content scraping is needed"""
        # Simple heuristic: if we didn't get much content, try Selenium
        if 'title' in data and not data['title']:
            return True
        if 'headings' in data and len(data['headings']) == 0:
            return True
        if 'paragraphs' in data and len(data['paragraphs']) == 0:
            return True
        return False