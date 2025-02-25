# data_collection/pubmed_scraper.py
from utils.common import enhanced_scraper
from utils.captcha_handler import handle_captcha
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random
def pubmed_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    for start in range(0, max_results, 20):
        url = f"https://pubmed.ncbi.nlm.nih.gov/?term={query}&sort=date&size=20&skip={start}"
        response = enhanced_scraper(url, session, captcha_handler=captcha_handler)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        articles = soup.find_all('article', class_='full-docsum')
        for article in articles:
            title = article.find('a', class_='docsum-title').text if article.find('a', class_='docsum-title') else 'No title'
            link = "https://pubmed.ncbi.nlm.nih.gov" + article.find('a', class_='docsum-title')['href'] if article.find('a', class_='docsum-title') else 'No link'
            authors = article.find('span', class_='docsum-authors full-authors').text if article.find('span', class_='docsum-authors full-authors') else 'No authors'
            journal = article.find('span', class_='docsum-journal-citation full-journal-citation').text if article.find('span', class_='docsum-journal-citation full-journal-citation') else 'No journal'
            publication_date = article.find('span', class_='docsum-pubdate').text if article.find('span', class_='docsum-pubdate') else 'No date'
            abstract = article.find('p', class_='docsum-snippet').text if article.find('p', class_='docsum-snippet') else 'No abstract'
            results.append({
                'title': title,
                'authors': authors,
                'journal': journal,
                'publication_date': publication_date,
                'link': link,
                'abstract': abstract,
                'source': 'PubMed'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results