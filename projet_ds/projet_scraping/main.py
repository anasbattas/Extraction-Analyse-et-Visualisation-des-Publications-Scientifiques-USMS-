# main.py
from data_collection.google_scholar_scraper import google_scholar_scraper
from data_collection.pubmed_scraper import pubmed_scraper
from data_collection.arxiv_scraper import arxiv_scraper
from data_collection.ieee_scraper import ieee_scraper
from data_collection.scopus_scraper import scopus_scraper
from data_collection.crossref_scraper import crossref_scraper

if __name__ == "__main__":
    query = "Sultan Moulay Slimane University"
    
    google_results = google_scholar_scraper(query, max_results=600)
    pubmed_results = pubmed_scraper(query, max_results=1000)
    arxiv_results = arxiv_scraper(query, max_results=3000)
    ieee_results = ieee_scraper(query, max_results=600)
    scopus_results = scopus_scraper(query, max_results=1000)
    crossref_results = crossref_scraper(query, max_results=1000)
    
    total_results = (len(google_results) + len(pubmed_results) + len(arxiv_results) +
                     len(ieee_results) + len(scopus_results) + len(crossref_results))
    print(f"Total combined publications: {total_results}")