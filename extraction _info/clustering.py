import numpy as np
from pymongo import MongoClient
from bson.objectid import ObjectId
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import traceback
from tqdm import tqdm

def vectorize_concepts(concepts_list):
    """Vectorise les listes de concepts en documents TF-IDF"""
    # Créer des documents non vides
    corpus = [' '.join(concepts) if concepts else 'no-concepts' for concepts in concepts_list]
    
    vectorizer = TfidfVectorizer(min_df=2, max_df=0.95, stop_words='english')
    X = vectorizer.fit_transform(corpus)
    return X, vectorizer

def perform_clustering(X, max_clusters=10):
    """Effectue le clustering K-means avec détermination automatique du nombre optimal de clusters"""
    n_samples = X.shape[0]
    
    if n_samples < 2:
        return np.zeros(n_samples, dtype=int), 0
    
    # Détermination du nombre optimal de clusters
    best_score = -1
    best_k = 1
    best_labels = np.zeros(n_samples)
    
    # Essayer différentes valeurs de k entre 2 et min(max_clusters, n_samples)
    k_range = range(2, min(max_clusters, n_samples) + 1)
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X)
        
        # Calcul du score de silhouette (uniquement si plus d'un cluster)
        if len(set(labels)) > 1:
            score = silhouette_score(X, labels)
            if score > best_score:
                best_score = score
                best_k = k
                best_labels = labels
    
    # Si aucun cluster valide n'a été trouvé, utiliser un seul cluster
    if best_k == 1:
        best_labels = np.zeros(n_samples, dtype=int)
    
    return best_labels, best_k

def get_cluster_themes(cluster_assignments, concepts_list, vectorizer):
    """Obtient les thèmes pour chaque cluster (top mots par TF-IDF)"""
    cluster_themes = {}
    for cluster_id in set(cluster_assignments):
        # Combiner tous les concepts du cluster
        cluster_concepts = ' '.join([
            concept for i, concepts in enumerate(concepts_list)
            if cluster_assignments[i] == cluster_id
            for concept in concepts
        ])
        
        # Vectoriser les concepts combinés
        if cluster_concepts.strip():
            X_cluster = vectorizer.transform([cluster_concepts])
            feature_names = vectorizer.get_feature_names_out()
            tfidf_scores = X_cluster.toarray()[0]
            top_indices = tfidf_scores.argsort()[-5:][::-1]
            themes = [feature_names[i] for i in top_indices]
        else:
            themes = ["no themes"]
        
        cluster_themes[cluster_id] = themes
    
    return cluster_themes

def run_clustering(db_name, collection_name):
    """Exécute le clustering et met à jour la collection MongoDB"""
    client = MongoClient('localhost', 27017)
    db = client[db_name]
    collection = db[collection_name]
    
    # Récupérer les documents avec les concepts
    documents = list(collection.find({"concepts": {"$exists": True}}))
    
    if not documents:
        print("Aucun document avec des concepts.")
        return
    
    print(f"Nombre de documents à clusteriser: {len(documents)}")
    
    # Préparer les données
    concepts_list = [doc.get('concepts', []) for doc in documents]
    doc_ids = [doc['_id'] for doc in documents]
    
    try:
        # Vectorisation
        X, vectorizer = vectorize_concepts(concepts_list)
        
        # Clustering
        cluster_assignments, num_clusters = perform_clustering(X)
        print(f"Clustering effectué avec {num_clusters} clusters")
        
        # Obtenir les thèmes des clusters
        cluster_themes = get_cluster_themes(cluster_assignments, concepts_list, vectorizer)
        
        # Mise à jour des documents
        for i, doc_id in enumerate(tqdm(doc_ids, desc="Mise à jour des documents")):
            cluster_id = int(cluster_assignments[i])
            update_data = {
                "cluster_info": {
                    "cluster_id": cluster_id,
                    "themes": cluster_themes[cluster_id]
                }
            }
            collection.update_one(
                {'_id': doc_id},
                {'$set': update_data}
            )
        
        print("Documents mis à jour avec les informations de cluster")
        
    except Exception as e:
        print(f"Erreur lors du clustering: {e}")
        traceback.print_exc()

if __name__ == '__main__':
    # Configuration
    DB_NAME = 'usms_publications_processed'
    COLLECTION_NAME = 'output_finalresult'  # Votre collection contenant les documents
    
    run_clustering(DB_NAME, COLLECTION_NAME)
    print("Traitement de clustering terminé avec succès")