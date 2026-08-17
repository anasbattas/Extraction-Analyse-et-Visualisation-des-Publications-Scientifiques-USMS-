import pandas as pd
import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from datetime import datetime
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from urllib.parse import urljoin

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["usms_publications"]

# Chargement du fichier CSV contenant la colonne "Nom et Prénom"
professors_df = pd.read_csv("professorsMissing.csv")

# Configuration du User-Agent
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
}

def handle_captcha(session, professor_name):
    query = professor_name.replace(" ", "+")
    url = f"https://scholar.google.com/scholar?q={query}"
    
    print(f"\n⚠️ CAPTCHA détecté pour {professor_name} – ouverture de Chrome avec Selenium...")
    
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    service = Service(executable_path="chromedriver")  # Vérifie que chromedriver est dans ton PATH
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.get(url)
    input("✅ Résolvez le CAPTCHA dans le navigateur puis appuyez sur Entrée ici...")
    
    # Transfert des cookies de Selenium vers la session requests
    cookies = driver.get_cookies()
    for cookie in cookies:
        session.cookies.set(cookie['name'], cookie['value'], domain=cookie['domain'])
    
    driver.quit()
    print("🔄 Cookies transférés depuis Selenium.")

def is_captcha(page_content):
    soup = BeautifulSoup(page_content, "html.parser")
    return "detected unusual traffic" in soup.text.lower() or "captcha" in soup.text.lower()

def extract_year(text):
    years = [int(word) for word in text.split() if word.isdigit() and len(word) == 4]
    return str(years[-1]) if years else "2000"

def scrape_professor(professor_name, collection):
    query = professor_name.replace(" ", "+")
    base_url = f"https://scholar.google.com/scholar?q={query}"
    url = base_url
    
    session = requests.Session()
    session.headers.update(headers)

    while True:
        try:
            print(f"\n🔍 Recherche de {professor_name} sur {url}...")
            response = session.get(url)

            if is_captcha(response.text):
                handle_captcha(session, professor_name)
                response = session.get(url)  # Réessayer après résolution du CAPTCHA

            soup = BeautifulSoup(response.text, "html.parser")
            results = soup.select(".gs_ri")

            if not results:
                print(f"❌ Aucun résultat pour {professor_name} sur cette page")
                break

            for result in results:
                try:
                    title_tag = result.select_one(".gs_rt")
                    title = title_tag.text.strip() if title_tag else None
                    link = title_tag.a["href"] if title_tag and title_tag.a else None

                    authors_info = result.select_one(".gs_a")
                    authors_text = authors_info.text if authors_info else ""
                    authors_part = authors_text.split("-")[0].strip()
                    venue_part = authors_text.split("-")[-1].strip() if "-" in authors_text else ""

                    year = extract_year(venue_part)

                    description_tag = result.select_one(".gs_rs")
                    description = description_tag.text.strip() if description_tag else None

                    nb_citations = 0
                    for a in result.select(".gs_fl a"):
                        if "Cited by" in a.text:
                            try:
                                nb_citations = int(a.text.split()[-1])
                            except:
                                nb_citations = 0

                    publication_data = {
                        "titre": title,
                        "auteurs": [a.strip() for a in authors_part.split(",")] if authors_part else [],
                        "date_publication": datetime.strptime(year, "%Y") if year else None,
                        "revue": venue_part if venue_part else None,
                        "volume": "Volume inconnu",
                        "numero": "Numéro inconnu",
                        "pages": "Pages inconnues",
                        "editeur": "Éditeur inconnu",
                        "description": description,
                        "nombre_citations": nb_citations,
                        "source": "Google Scholar"
                    }

                    collection.insert_one(publication_data)
                    print(f"✅ Publication ajoutée: {title[:50] if title else 'Sans titre'}...")

                    time.sleep(random.uniform(5, 10))

                except Exception as pub_error:
                    print(f"⚠️ Erreur publication: {pub_error}")

            # Recherche du lien vers la page suivante
            next_page = soup.find('a', class_='gs_ico_nav_next')
            if next_page and next_page.has_attr('href'):
                next_url = urljoin('https://scholar.google.com/', next_page['href'])
                url = next_url
                print("➡ Passage à la page suivante...")
                time.sleep(random.uniform(10, 15))  # Pause plus longue entre les pages
            else:
                print(f"ℹ️ Fin des publications pour {professor_name}")
                break

        except Exception as e:
            print(f"❌ Erreur lors du scraping: {e}")
            break

# === Boucle principale ===
for index, row in professors_df.iterrows():
    professor_name = row["Nom et Prénom"]
    print(f"\n📘 Début scraping pour {professor_name}")
    collection_name = professor_name.replace(" ", "_").lower()
    collection = db[collection_name]

    scrape_professor(professor_name, collection)
    time.sleep(random.uniform(15, 30))
