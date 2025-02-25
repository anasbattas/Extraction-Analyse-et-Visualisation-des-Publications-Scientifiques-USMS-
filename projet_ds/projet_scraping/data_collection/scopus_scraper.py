# data_collection/scopus_scraper.py
from utils.common import enhanced_scraper
from utils.captcha_handler import handle_captcha
from database.mongodb import MongoDB
from scripts.config import COLLECTION_NAME
import requests
from bs4 import BeautifulSoup
import time
import random
def scopus_scraper(query, max_results=1000):
    results = []
    session = requests.Session()
    captcha_handler = handle_captcha  # Import handle_captcha from utils/captcha_handler.py
    
    base_url = "https://www.scopus.com/search/form.uri"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    for start in range(0, max_results, 25):
        url = f"{base_url}?sort=ranks&resultsPerPage=25&offset={start}&query={query}"
        response = enhanced_scraper(url, session, headers, captcha_handler=captcha_handler)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        articles = soup.find_all('div', class_='result-item')
        for article in articles:
            title = article.find('h2', class_='title').text.strip() if article.find('h2', class_='title') else 'No title'
            link = article.find('a')['href'] if article.find('a') else 'No link'
            authors = article.find('span', class_='authors').text.strip() if article.find('span', class_='authors') else 'No authors'
            journal = article.find('span', class_='journal').text.strip() if article.find('span', class_='journal') else 'No journal'
            publication_date = article.find('span', class_='publication-date').text.strip() if article.find('span', class_='publication-date') else 'No date'
            abstract = article.find('p', class_='description').text.strip() if article.find('p', class_='description') else 'No abstract'
            results.append({
                'title': title,
                'authors': authors,
                'journal': journal,
                'publication_date': publication_date,
                'link': link,
                'abstract': abstract,
                'source': 'Scopus'
            })
        
        time.sleep(random.uniform(1, 3))
    
    MongoDB().insert_many(results)
    return results