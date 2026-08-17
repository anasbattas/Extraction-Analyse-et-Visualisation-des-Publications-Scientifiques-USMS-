import spacy
from spacy.matcher import Matcher
import re
from datetime import datetime
from transformers import pipeline
import torch
import json
from pymongo import MongoClient
from bson.objectid import ObjectId
from tqdm import tqdm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np

# 1) Chargement des modèles
nlp = spacy.load("en_core_web_sm")
concept_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli", device=0 if torch.cuda.is_available() else -1)
result_summarizer = pipeline("summarization", model="t5-small", device=0 if torch.cuda.is_available() else -1)
title_extractor = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english", device=0 if torch.cuda.is_available() else -1)

# 2) Liste étendue de mots-clés pour les concepts
CONCEPT_KEYWORDS = [
    # Apprentissage automatique et IA
    "Machine Learning", "Deep Learning", "Artificial Intelligence", "Neural Network", "Convolutional Neural Network", "Reinforcement Learning", 
    "Transfer Learning", "Graph Neural Network", "Generative Adversarial Network", "GAN", "Explainable AI", "Computer Vision", "Natural Language Processing", 
    "NLP", "Transformers", "BERT", "GPT", "Vision Language Models", "Multimodal AI", "AI Ethics", "AI Governance", "AI Alignment", "AI Safety",
    # Algorithmes classiques
    "Support Vector Machine", "Random Forest", "Decision Tree", "Naive Bayes", "Logistic Regression", "K-Means", "Hierarchical Clustering", 
    "Bayesian Network", "Gradient Boosting", "XGBoost", "LightGBM", "CatBoost", "Ensemble Learning", "Active Learning", "Semi-Supervised Learning",
    # Séries temporelles et séquences
    "Long Short Term Memory", "LSTM", "Time Series Analysis", "ARIMA", "Prophet", "VAR", "SARIMA", "Temporal Convolutional Networks", 
    "Transformer for Time Series", "Recurrent Neural Networks", "Temporal Point Processes",
    # Traitement de données et Big Data
    "Big Data", "Data Mining", "Feature Selection", "Dimensionality Reduction", "Principal Component Analysis", "Cluster Analysis", 
    "Anomaly Detection", "Outlier Detection", "Data Wrangling", "Data Augmentation", "Data Governance", "Data Quality", "Data Lineage",
    # Infrastructure et technologies associées
    "Internet of Things", "IoT", "Cloud Computing", "Edge Computing", "Fog Computing", "Serverless Architecture", "Microservices", 
    "Distributed Systems", "HDFS", "MapReduce", "Apache Spark", "Kafka", "Kubernetes", "Docker", "Containerization",
    # Sécurité et Blockchain
    "Blockchain", "Cryptography", "Zero-Knowledge Proofs", "Homomorphic Encryption", "Post-Quantum Cryptography", "Smart Contracts", 
    "Decentralized Applications", "Privacy-Preserving Technologies", "Federated Learning", "Differential Privacy",
    # Optimisation et métaheuristiques
    "Optimization", "Evolutionary Algorithms", "Genetic Algorithm", "Particle Swarm Optimization", "Ant Colony Optimization", 
    "Simulated Annealing", "Tabu Search", "Linear Programming", "Integer Programming", "Dynamic Programming",
    # Autres domaines spécialisés
    "Speech Recognition", "Image Segmentation", "Anomaly Detection", "Recommendation Systems", "Collaborative Filtering", 
    "Content-Based Filtering", "Hybrid Filtering", "Computational Biology", "Bioinformatics", "Quantum Computing", "Quantum Machine Learning", 
    "Neuromorphic Computing", "Robotic Process Automation", "Digital Twins", "Cyber-Physical Systems", "Causal Inference", 
    "Explainable AI", "AI Explainability", "Adversarial Machine Learning", "AI Fairness", "Model Compression", "Knowledge Distillation",
    # Domaines applicatifs
    "Healthcare AI", "AI in Finance", "AI in Education", "AI in Agriculture", "AI in Manufacturing", "AI in Retail", 
    "AI in Marketing", "AI in Transportation", "AI in Energy", "AI in Climate Science", "AI in Astronomy", "AI in Robotics",
    # Technologie et outils
    "TensorFlow", "PyTorch", "Keras", "scikit-learn", "Pandas", "NumPy", "Apache Spark", "Hadoop", "Dask", "Ray", 
    "MLflow", "WandB", "Neptune", "Airflow", "Kubeflow", "Docker", "Kubernetes", "Terraform", "AWS", "Azure", "GCP",
    # Méthodologies et processus
    "MLOps", "DevOps", "DataOps", "AIOps", "Model Lifecycle Management", "Experiment Tracking", "Model Versioning", 
    "Continuous Integration/Continuous Deployment (CI/CD)", "Reproducibility", "Replicability", "Benchmarking", "Model Evaluation"
]

# 3) Fonctions de prédiction
def predict_title(text):
    
    doc = nlp(text[:500])
    candidates = [sent.text.strip() for sent in doc.sents if len(sent) > 10]
    if candidates:
        results = title_extractor(candidates[:3])
        return sorted(zip(candidates[:3], results), key=lambda x: x[1]['score'], reverse=True)[0][0]
    return "Titre non détecté"

def predict_authors(text):
    doc = nlp(text[:1000])
    authors = set()
    for ent in doc.ents:
        if ent.label_ == "PERSON" and doc[ent.start].i < 200:
            authors.add(ent.text)
    return list(authors)

def predict_date(text):
    date_pattern = r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b"
    match = re.search(date_pattern, text)
    return match.group() if match else "Date non détectée"

def predict_concepts(lemmas_text):
    result = concept_classifier(lemmas_text, CONCEPT_KEYWORDS, multi_label=True)
    labels = result.get('labels', [])
    scores = result.get('scores', [])
    concepts = [kw for kw, score in zip(labels, scores) if score > 0.8]
    if not concepts and labels:
        concepts = [labels[0]]
    return concepts

def predict_results(lemmas_text):
    words = lemmas_text.split()
    length = len(words)
    if length < 20:
        max_len, min_len = length, max(1, length // 2)
    else:
        max_len, min_len = min(50, length // 2), max(10, length // 3)
    min_len = min(min_len, max_len)
    summary = result_summarizer(lemmas_text[:1000], max_length=max_len, min_length=min_len, do_sample=False)[0]['summary_text']
    return summary.split('. ')[:3]

# Fonction pour extraire les collaborations
# Modification dans la fonction extract_collaborations
# Modification dans la fonction extract_collaborations
def extract_collaborations(authors, professor_collection):
    # Fonction d'aide pour normaliser les noms
    def normalize_name(name):
        return name.lower().replace('_', '').replace(',', '').strip()
    
    professor_normalized = normalize_name(professor_collection)
    other_authors = []
    
    for author in authors:
        author_normalized = normalize_name(author)
        # Exclure les auteurs qui correspondent au professeur après normalisation
        if author_normalized != professor_normalized:
            other_authors.append(author)
    
    # Vérifier s'il y a au moins un autre auteur pour former une collaboration
    if len(other_authors) < 1:
        return []
    
    # Créer des collaborations uniquement avec les auteurs valides
    return [{"professor1": professor_collection, "professor2": a} for a in other_authors]

# Fonctions pour le clustering
def vectorize_concepts(concepts_list):
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform([' '.join(concepts) for concepts in concepts_list])
    return X, vectorizer

def perform_clustering(X, n_clusters=5):
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    return kmeans.fit_predict(X)

def analyze_clusters(cluster_assignments, concepts_list, vectorizer):
    cluster_themes = {}
    for cluster in set(cluster_assignments):
        cluster_concepts = ' '.join([
            concept for i, concepts in enumerate(concepts_list)
            if cluster_assignments[i] == cluster
            for concept in concepts
        ])
        X_cluster = vectorizer.transform([cluster_concepts])
        feature_names = vectorizer.get_feature_names_out()
        tfidf_scores = X_cluster.toarray()[0]
        top_indices = tfidf_scores.argsort()[-5:][::-1]
        cluster_themes[cluster] = [feature_names[i] for i in top_indices]
    return cluster_themes

# Fonction auxiliaire pour parser la date
def parse_date_field(field):
    if isinstance(field, dict):
        val = field.get('$date')
        if isinstance(val, (int, float)):
            return datetime.utcfromtimestamp(val/1e3).strftime('%Y-%m-%d')
        if isinstance(val, str):
            return val
    if isinstance(field, datetime):
        return field.strftime('%Y-%m-%d')
    return "Date non détectée"

# 4) Traitement principal
def process_mongodb_data(db, collection_name, output_collection_name):
    source = db[collection_name]
    output = db[output_collection_name]
    output.delete_many({})

    query = {'content.description': {'$exists': True, '$ne': ''}}
    cursor = source.find(query)
    total = source.count_documents(query)

    with tqdm(total=total, desc="Traitement des documents") as bar:
        for doc in cursor:
            try:
                text = doc['content']['description'] or ''
                if not text.strip():
                    bar.update(1)
                    continue

                authors = doc.get('metadata', {}).get('authors', []) or predict_authors(text)
                date_field = doc.get('metadata', {}).get('publication_date')
                date = parse_date_field(date_field)

                title_lemmas = ' '.join(doc['content'].get('title_lemmas', []))
                desc_lemmas = ' '.join(doc['content'].get('description_lemmas', []))
                lemmas = f"{title_lemmas} {desc_lemmas}" or ' '.join(
                    doc['content'].get('title_tokens', {}).get('tokens', []) + doc['content'].get('description_tokens', {}).get('tokens', [])
                )

                professor_collection = doc.get('metadata', {}).get('professor_collection', 'Non identifié')

                # Extraire les collaborations en utilisant professor_collection comme prof1
                collaborations = extract_collaborations(authors, professor_collection)

                enriched = {
                    '_id': doc['_id'],
                    'title': predict_title(text),
                    'authors': authors,
                    'date': date,
                    'concepts': predict_concepts(lemmas),
                    'results': predict_results(lemmas),
                    'collaborations': collaborations,
                    'professor_collection': professor_collection
                }
                output.insert_one(enriched)
            except Exception as e:
                print(f"Erreur doc {doc.get('_id')}: {e}")
            finally:
                bar.update(1)

    # Ajout du clustering
    enriched_pubs = list(output.find({}, {'_id': 1, 'concepts': 1}))
    if not enriched_pubs:
        print("Aucune publication à clusteriser.")
        return

    concepts_list = [doc['concepts'] for doc in enriched_pubs]
    doc_ids = [str(doc['_id']) for doc in enriched_pubs]

    X, vectorizer = vectorize_concepts(concepts_list)
    cluster_assignments = perform_clustering(X)
    cluster_themes = analyze_clusters(cluster_assignments, concepts_list, vectorizer)

    for i, doc_id in enumerate(doc_ids):
        output.update_one(
            {'_id': ObjectId(doc_id)},
            {'$set': {'cluster': int(cluster_assignments[i])}}
        )

    cluster_collection = db['publication_clusters']
    cluster_collection.delete_many({})
    for cluster, themes in cluster_themes.items():
        cluster_collection.insert_one({
            'cluster_id': int(cluster),
            'themes': themes,
            'publication_count': int(sum(1 for x in cluster_assignments if x == cluster))
        })

    print("Clustering terminé.")

# 5) Exécution
if __name__ == '__main__':
    client = MongoClient('localhost', 27017)
    db = client['usms_publications_processed']
    process_mongodb_data(db, 'test1', 'output_finalresult')
    print("Traitement terminé.")
#marche bien