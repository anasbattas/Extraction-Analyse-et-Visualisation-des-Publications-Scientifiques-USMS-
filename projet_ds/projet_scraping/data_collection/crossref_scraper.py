# data_collection/crossref_scraper.py
from utils.common import enhanced_scraper
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random

def crossref_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    base_url = "https://api.crossref.org/works"
    for start in range(0, max_results, 20):
        url = f"{base_url}?query={query}&offset={start}&rows=20"
        response = enhanced_scraper(url, session, captcha_handler=captcha_handler)
        data = response.json()
        
        for item in data['message']['items']:
            title = item.get('title', ['No title'])[0]
            authors = [author['given'] + ' ' + author['family'] for author in item.get('author', [])] if item.get('author') else ['No authors']
            link = item.get('URL', 'No link')
            abstract = item.get('abstract', 'No abstract')
            publication_date = item.get('created', {}).get('date-time', 'No date')
            results.append({
                'title': title,
                'authors': authors,
                'link': link,
                'abstract': abstract,
                'publication_date': publication_date,
                'source': 'Crossref'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results