# utils/common.py
import requests
from bs4 import BeautifulSoup
import time
import random
from utils.captcha_handler import handle_captcha

def enhanced_scraper(url, session, headers=None, captcha_handler=None):
    response = session.get(url, headers=headers or {'User-Agent': 'Mozilla/5.0'})
    
    if response.status_code == 429 or 'captcha' in response.text.lower():
        print(f"CAPTCHA detected on {url}")
        if captcha_handler:
            captcha_cookies = captcha_handler(url)
            for cookie in captcha_cookies:
                session.cookies.set(cookie['name'], cookie['value'])
            response = session.get(url, headers=headers or {'User-Agent': 'Mozilla/5.0'})
    
    return response