# data_collection/google_scholar_scraper.py

from utils.common import enhanced_scraper
from utils.captcha_handler import handle_captcha
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random

def google_scholar_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    for start in range(0, max_results, 10):
        url = f"https://scholar.google.com/scholar?start={start}&q={query}"
        response = enhanced_scraper(url, session, captcha_handler=captcha_handler)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        for item in soup.find_all('div', class_='gs_ri'):
            title = item.find('h3').text if item.find('h3') else 'No title'
            authors = item.find('div', class_='gs_a').text if item.find('div', class_='gs_a') else 'No authors'
            link = item.find('a')['href'] if item.find('a') else 'No link'
            abstract = item.find('div', class_='gs_rs').text if item.find('div', class_='gs_rs') else 'No abstract'
            results.append({
                'title': title,
                'authors': authors,
                'link': link,
                'abstract': abstract,
                'source': 'Google Scholar'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results