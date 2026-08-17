from pymongo import MongoClient
from neo4j import GraphDatabase
import os

# Configuration des connexions
MONGO_URI = "mongodb://localhost:27017"
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "anasanas"

# Connexion à MongoDB
mongo_client = MongoClient(MONGO_URI)
db = mongo_client['usms_publications_processed']
collection = db['resultofall']

# Connexion à Neo4j
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def migrate_data():
    with driver.session() as session:
        for doc in collection.find():
            # Création des Professeurs
            professors = doc.get('professors', [])
            prof_names = [prof['name'] for prof in professors]
            
            for professor in professors:
                session.execute_write(
                    create_professor,
                    professor['name'],
                    professor.get('university', '')
                )
            
            # Création du Cluster
            cluster_id = doc.get('cluster', -1)
            cluster_info = doc.get('cluster_info', {})
            themes = cluster_info.get('themes', [])
            
            session.execute_write(
                create_cluster,
                cluster_id,
                themes
            )
            
            # Création des Concepts
            concepts = doc.get('concepts', [])
            for concept in concepts:
                session.execute_write(
                    create_concept,
                    concept
                )
            
            # Création des Papers et relations
            papers = doc.get('papers', [])
            for paper in papers:
                # Création du Paper
                session.execute_write(
                    create_paper,
                    paper['title'],
                    paper.get('publication_date', ''),
                    paper.get('source', ''),
                    paper.get('journal', '')
                )
                
                # Relations PAPER -> AUTHOR
                authors = paper.get('authors', [])
                for author in authors:
                    session.execute_write(
                        link_paper_author,
                        paper['title'],
                        author
                    )
                
                # Relations PAPER -> CONCEPT
                for concept in concepts:
                    session.execute_write(
                        link_paper_concept,
                        paper['title'],
                        concept
                    )
                
                # Relation PAPER -> CLUSTER
                session.execute_write(
                    link_paper_cluster,
                    paper['title'],
                    cluster_id
                )
            
            # Création des Collaborations
            collaborations = doc.get('collaborations', [])
            for collab in collaborations:
                prof1 = collab.get('professor1', '')
                prof2 = collab.get('professor2', '')
                
                if prof1 and prof2 and prof1 in prof_names and prof2 in prof_names:
                    session.execute_write(
                        create_collaboration,
                        prof1,
                        prof2
                    )

def create_professor(tx, name, university):
    tx.run(
        "MERGE (p:Professor {name: $name}) "
        "ON CREATE SET p.university = $university",
        name=name, university=university
    )

def create_paper(tx, title, publication_date, source, journal):
    tx.run(
        "MERGE (pap:Paper {title: $title}) "
        "ON CREATE SET "
        "   pap.publication_date = $publication_date, "
        "   pap.source = $source, "
        "   pap.journal = $journal",
        title=title,
        publication_date=publication_date,
        source=source,
        journal=journal
    )

def create_concept(tx, name):
    tx.run(
        "MERGE (c:Concept {name: $name})",
        name=name
    )

def create_cluster(tx, cluster_id, themes):
    tx.run(
        "MERGE (cl:Cluster {cluster_id: $cluster_id}) "
        "SET cl.themes = $themes",
        cluster_id=cluster_id,
        themes=themes
    )

def link_paper_author(tx, paper_title, author_name):
    tx.run(
        "MATCH (pap:Paper {title: $paper_title}) "
        "MATCH (prof:Professor {name: $author_name}) "
        "MERGE (pap)-[:AUTHORED_BY]->(prof)",
        paper_title=paper_title,
        author_name=author_name
    )

def link_paper_concept(tx, paper_title, concept_name):
    tx.run(
        "MATCH (pap:Paper {title: $paper_title}) "
        "MATCH (c:Concept {name: $concept_name}) "
        "MERGE (pap)-[:HAS_CONCEPT]->(c)",
        paper_title=paper_title,
        concept_name=concept_name
    )

def link_paper_cluster(tx, paper_title, cluster_id):
    tx.run(
        "MATCH (pap:Paper {title: $paper_title}) "
        "MATCH (cl:Cluster {cluster_id: $cluster_id}) "
        "MERGE (pap)-[:IN_CLUSTER]->(cl)",
        paper_title=paper_title,
        cluster_id=cluster_id
    )

def create_collaboration(tx, prof1, prof2):
    # Évite les relations réflexives
    if prof1 != prof2:
        tx.run(
            "MATCH (p1:Professor {name: $prof1}) "
            "MATCH (p2:Professor {name: $prof2}) "
            "MERGE (p1)-[:COLLABORATES_WITH]-(p2)",
            prof1=prof1,
            prof2=prof2
        )

if __name__ == "__main__":
    migrate_data()
    print("Migration terminée avec succès!")