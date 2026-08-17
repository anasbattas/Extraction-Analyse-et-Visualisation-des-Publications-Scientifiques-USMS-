import pandas as pd
from scholarly import scholarly, ProxyGenerator
from pymongo import MongoClient
from datetime import datetime
import webbrowser
import time
import random

# Configuration d'un User-Agent personnalisé
pg = ProxyGenerator()
pg.ScholarlyUserAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
scholarly.use_proxy(pg)

# Connexion MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["usms_publications"]

# Charger le CSV des professeurs
professors_df = pd.read_csv("professors.csv")

def check_for_captcha(e):
    captcha_indicators = ["captcha", "service requires", "unusual traffic", "cannot fetch from google scholar", "429"]
    return any(indicator in str(e).lower() for indicator in captcha_indicators)

def handle_captcha(professor_name):
    search_url = f"https://scholar.google.com/scholar?q={professor_name.replace(' ', '+')}"#url ne peut pas contenir des espaces
    print(f"\n⚠️ CAPTCHA détecté pour la recherche: {professor_name}")
    print("🔓 Ouverture de la recherche dans le navigateur...")
    webbrowser.open(search_url)
    input("✅ Appuyez sur Entrée APRÈS avoir résolu le CAPTCHA et laissé la page SE CHARGER COMPLÈTEMENT...")

def scrape_professor_publications(professor_name, collection):
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            print(f"🔍 Recherche de {professor_name}...")
            search_query = scholarly.search_author(professor_name)
            author = next(search_query)          #But : Récupérer le premier résultat de la recherche.
            author_filled = scholarly.fill(author)  #Récupère les détails complets du profil

            for pub in author_filled["publications"]:
                try:
                    detailed_pub = scholarly.fill(pub)  # Récupère les métadonnées détaillées
                    # Délai aléatoire entre 10 et 20 secondes
                    sleep_time = random.uniform(2,5)
                    print(f"⏳ Attente de {sleep_time:.1f} secondes...")
                    time.sleep(sleep_time)          

                    publication_data = {
                    "titre": detailed_pub.get("bib", {}).get("title", "Titre inconnu"), #"bib" est le conteneur des données bibliographiques 
                    "auteurs": detailed_pub.get("bib", {}).get("author", "Auteurs inconnus").split(" and "),
                    "date_publication": datetime.strptime(str(detailed_pub.get("bib", {}).get("pub_year", "2000")), "%Y") if detailed_pub.get("bib", {}).get("pub_year") else None,
                    "revue": detailed_pub.get("bib", {}).get("venue", "Revue inconnue"),
                    "volume": detailed_pub.get("bib", {}).get("volume", "Volume inconnu"),
                    "numero": detailed_pub.get("bib", {}).get("number", "Numéro inconnu"),
                    "pages": detailed_pub.get("bib", {}).get("pages", "Pages inconnues"),
                    "editeur": detailed_pub.get("bib", {}).get("publisher", "Éditeur inconnu"),
                    "description": detailed_pub.get("bib", {}).get("abstract", "Description inconnue"),
                    "nombre_citations": detailed_pub.get("num_citations", 0),
                    "source": "Google Scholar"
                }

                    collection.insert_one(publication_data)
                    print(f"✅ Publication ajoutée: {publication_data['titre'][:50]}...")

                except Exception as inner_e:
                    if check_for_captcha(inner_e):
                        handle_captcha(professor_name)
                        retry_count += 1
                        continue
                    else:
                        print(f"⚠️ Erreur publication: {str(inner_e)}")
            break

        except StopIteration:
            print(f"❌ Aucun résultat pour {professor_name}")
            break
        except Exception as e:
            if check_for_captcha(e):
                handle_captcha(professor_name)
                retry_count += 1
                time.sleep(30)
            else:
                print(f"❌ Erreur majeure: {str(e)}")
                break

# Traitement principal avec gestion de délai
for index, row in professors_df.iterrows():
    professor_name = row["Nom et Prénom"]
    print(f"\n📘 Début du scraping pour {professor_name}")
    
    collection_name = professor_name.replace(" ", "_").lower()
    collection = db[collection_name]
    
    scrape_professor_publications(professor_name, collection)
    
    # Délai aléatoire entre chaque professeur
    sleep_time = random.uniform(10, 15)
    print(f"⏳ Attente de {sleep_time:.1f} secondes avant le prochain professeur...")
    time.sleep(sleep_time)