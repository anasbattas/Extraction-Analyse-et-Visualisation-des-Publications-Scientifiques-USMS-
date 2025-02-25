# data_collection/ieee_scraper.py
from utils.common import enhanced_scraper
from utils.captcha_handler import handle_captcha
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random

def ieee_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    for start in range(0, max_results, 20):
        url = f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={query}&newsearch=true&startRecord={start}&rowsPerPage=20"
        response = enhanced_scraper(url, session, captcha_handler=captcha_handler)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        articles = soup.find_all('div', class_='List-results-items')
        for article in articles:
            title = article.find('h2', class_='title').text.strip() if article.find('h2', class_='title') else 'No title'
            link = "https://ieeexplore.ieee.org" + article.find('a')['href'] if article.find('a') else 'No link'
            authors = article.find('ul', class_='authors').text.strip() if article.find('ul', class_='authors') else 'No authors'
            journal = article.find('div', class_='publisher-info-container').text.strip() if article.find('div', class_='publisher-info-container') else 'No journal'
            publication_date = article.find('div', class_='publication-year').text.strip() if article.find('div', class_='publication-year') else 'No date'
            abstract = article.find('div', class_='abstract').text.strip() if article.find('div', class_='abstract') else 'No abstract'
            results.append({
                'title': title,
                'authors': authors,
                'journal': journal,
                'publication_date': publication_date,
                'link': link,
                'abstract': abstract,
                'source': 'IEEE Xplore'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results