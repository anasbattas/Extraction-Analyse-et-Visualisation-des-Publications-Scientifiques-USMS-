# data_collection/arxiv_scraper.py
from utils.common import enhanced_scraper
from utils.captcha_handler import handle_captcha
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random

def arxiv_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    for start in range(0, max_results, 50):
        url = f"http://export.arxiv.org/api/query?search_query={query}&start={start}&max_results=50"
        response = enhanced_scraper(url, session, captcha_handler=captcha_handler)
        soup = BeautifulSoup(response.text, 'xml')
        
        for entry in soup.find_all('entry'):
            title = entry.find('title').text if entry.find('title') else 'No title'
            authors = [author.find('name').text for author in entry.find_all('author')] if entry.find_all('author') else ['No authors']
            link = entry.find('id').text if entry.find('id') else 'No link'
            abstract = entry.find('summary').text if entry.find('summary') else 'No abstract'
            publication_date = entry.find('published').text if entry.find('published') else 'No date'
            results.append({
                'title': title,
                'authors': authors,
                'link': link,
                'abstract': abstract,
                'publication_date': publication_date,
                'source': 'ArXiv'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results