import streamlit as st
from neo4j import GraphDatabase
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
from pyvis.network import Network
import matplotlib.pyplot as plt
import community as community_louvain
import numpy as np
from datetime import datetime

# Configuration Neo4j
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "anasanas"

# Initialisation du driver Neo4j
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def run_query(query, params=None, limit=10000):
    """Exécute une requête Neo4j avec gestion de la mémoire et pagination"""
    try:
        with driver.session() as session:
            # Ajout d'une limite par défaut pour éviter les dépassements de mémoire
            if "LIMIT" not in query.upper():
                query += f" LIMIT {limit}"
                
            result = session.run(query, params)
            return pd.DataFrame([r.values() for r in result], columns=result.keys())
    except Exception as e:
        st.error(f"Erreur Neo4j: {str(e)}")
        return pd.DataFrame()

# Configuration de la page avec nouveau thème
# Configuration de la page avec nouveau thème
st.set_page_config(
    page_title="Academic Knowledge Graph", 
    layout="wide", 
    page_icon="🧠",
    initial_sidebar_state="expanded"
)

# Appliquer le thème visuel professionnel avec corrections
st.markdown(f"""
<style>
    /* Couleurs principales */
    :root {{
        --primary-dark: #2c3e50;
        --primary: #3498db;
        --secondary: #9b59b6;
        --accent: #1abc9c;
        --background: #f8f9fa;
        --card: #ffffff;
        --text: #2c3e50;
        --success: #27ae60;
    }}
    
    /* Structure globale */
    .stApp {{
        background-color: var(--background);
        color: var(--text);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }}
    
    /* Titres et en-têtes */
    h1, h2, h3, h4, h5, h6 {{
        color: var(--primary-dark) !important;
        border-bottom: 2px solid var(--accent);
        padding-bottom: 8px;
    }}
    
    /* Cartes et conteneurs */
    .css-1cpxqw2, .st-bq, .stPlotlyChart {{
        background-color: var(--card) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08) !important;
        border: 1px solid #e0e0e0 !important;
        padding: 20px !important;
    }}
    
    /* Métriques */
    .stMetric {{
        background: linear-gradient(135deg, var(--primary-dark), var(--primary)) !important;
        border-radius: 12px !important;
        padding: 15px !important;
        transition: transform 0.3s ease;
    }}
    .stMetric:hover {{
        transform: translateY(-3px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }}
    /* MODIFICATION ICI : Changer la couleur du texte des métriques en blanc */
    .stMetricLabel {{
        color: white !important;
        font-size: 0.95rem !important;
    }}
    .stMetricValue {{
        color: white !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }}
    
    /* Sidebar - Corrections importantes */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, var(--primary-dark), #1a2530) !important;
        color: white !important;
        padding: 20px !important;
    }}
    
    /* CORRECTIONS POUR LA BARRE LATÉRALE */
    
    /* Titre "Filtres" visible */
    [data-testid="stSidebar"] h2 {{
        color: white !important;
        font-size: 1.8rem !important;
        margin-bottom: 20px !important;
    }}
    
    /* Étiquettes des filtres visibles */
    [data-testid="stSidebar"] label {{
        color: white !important;
        font-weight: 500 !important;
        margin-top: 15px !important;
    }}
    
    /* Correction des sélecteurs multiselect */
    [data-baseweb="select"] div {{
        background-color: rgba(255,255,255,0.15) !important;
        color: white !important;
        border-radius: 8px !important;
        border: none !important;
    }}
    
    /* Icônes dans les sélecteurs */
    [data-baseweb="select"] svg {{
        fill: white !important;
    }}
    
    /* Options dans les menus déroulants */
    [role="listbox"] li {{
        background-color: #2c3e50 !important;
        color: white !important;
    }}
    
    [role="listbox"] li:hover {{
        background-color: #3498db !important;
    }}
    
    /* Correction des tags sélectionnés */
    [data-baseweb="tag"] {{
        background-color: var(--accent) !important;
        color: white !important;
        border-radius: 12px !important;
    }}
    
    /* Slider visible */
    [data-testid="stSlider"] .st-c7 {{
        color: white !important;
    }}
    
    /* Alertes dans la sidebar */
    [data-testid="stSidebar"] .stAlert {{
        background-color: rgba(255,255,255,0.1) !important;
        border-left: 4px solid var(--accent) !important;
        color: white !important;
    }}
    
    [data-testid="stSidebar"] .stAlert .markdown-text-container {{
        color: white !important;
    }}
    
    /* Tabs */
    [role="tablist"] {{
        background: var(--card) !important;
        padding: 8px !important;
        border-radius: 8px !important;
        margin-bottom: 15px;
    }}
    [aria-selected="true"] {{
        background: linear-gradient(90deg, var(--accent), #16a085) !important;
        color: white !important;
        font-weight: bold !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }}
    
    /* Boutons et contrôles */
    .stSlider [role="slider"] {{
        background: var(--accent) !important;
    }}
    .stSelectbox:focus, .stTextInput:focus {{
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 2px rgba(26, 188, 156, 0.2);
    }}
    
    /* Tableaux */
    table {{
        border-radius: 8px !important;
        overflow: hidden !important;
        border: 1px solid #e0e0e0 !important;
    }}
    thead tr {{
        background: linear-gradient(90deg, var(--secondary), #8e44ad) !important;
        color: white !important;
    }}
    thead tr th {{
        font-weight: 600 !important;
    }}
    tbody tr:nth-child(even) {{
        background-color: rgba(155, 89, 182, 0.05) !important;
    }}
    tbody tr:hover {{
        background-color: rgba(52, 152, 219, 0.1) !important;
    }}
    
    /* Graphiques spécifiques */
    .network-graph {{
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }}
    
    /* Spinner et animations */
    .stSpinner > div {{
        border-color: var(--accent) transparent transparent transparent !important;
    }}
    
    /* Boutons de la sidebar */
    .stButton button {{
        background: linear-gradient(90deg, var(--accent), #16a085) !important;
        color: white !important;
        border-radius: 8px !important;
        border: none !important;
    }}
</style>
""", unsafe_allow_html=True)

st.title("🔬 Academic Knowledge Explorer")
st.markdown("### Visualisation avancée des collaborations et productions académiques")

# Sidebar avec filtres
with st.sidebar:
    st.header("🔍 Filtres")
    st.image("https://neo4j.com/wp-content/themes/neo4jweb/assets/images/logo-download-neo4j.svg", width=150)
    
    # Chargement progressif des données
    with st.spinner("Chargement des options..."):
        # Récupérer les options pour les filtres avec pagination
        professors = run_query(
            "MATCH (p:Professor) RETURN p.name AS name ORDER BY name", 
            limit=5000
        )
        professors = professors['name'].tolist() if not professors.empty else []
        
        clusters = run_query(
            "MATCH (c:Cluster) RETURN DISTINCT c.cluster_id AS id", 
            limit=100
        )
        clusters = sorted(clusters['id'].tolist()) if not clusters.empty else []
        
        concepts = run_query(
            "MATCH (c:Concept) RETURN c.name AS name ORDER BY name", 
            limit=1000
        )
        concepts = concepts['name'].tolist() if not concepts.empty else []
    
    selected_prof = st.multiselect("Sélectionnez des professeurs:", professors)
    selected_cluster = st.multiselect("Sélectionnez des clusters:", clusters)
    selected_concept = st.multiselect("Sélectionnez des concepts:", concepts)
    
    date_range = st.slider("Année de publication:", 
                           min_value=1990, 
                           max_value=2025, 
                           value=(2000, 2025))
    
    st.markdown("---")
    st.info("ℹ️ Explorez les collaborations universitaires, publications et clusters de recherche")
    st.warning("⚠️ Les données sont limitées pour éviter les dépassements de mémoire")

# Section 1: Statistiques globales optimisées sans APOC
st.header("📊 Tableau de Bord Académique")

@st.cache_data(ttl=300)
def get_summary_stats():
    """Récupère les statistiques sommaires avec des requêtes optimisées sans APOC"""
    stats = {
        "prof_count": 0,
        "paper_count": 0,
        "collab_count": 0,
        "cluster_count": 0
    }
    
    # Récupération sécurisée des statistiques
    try:
        prof_count_df = run_query("MATCH (p:Professor) RETURN count(p) AS count", limit=1)
        if not prof_count_df.empty:
            stats["prof_count"] = prof_count_df.iloc[0]['count']
    except:
        pass
    
    try:
        paper_count_df = run_query("MATCH (p:Paper) RETURN count(p) AS count", limit=1)
        if not paper_count_df.empty:
            stats["paper_count"] = paper_count_df.iloc[0]['count']
    except:
        pass
    
    try:
        collab_count_df = run_query("MATCH ()-[r:COLLABORATES_WITH]-() RETURN count(r)/2 AS count", limit=1)
        if not collab_count_df.empty:
            stats["collab_count"] = int(collab_count_df.iloc[0]['count'])
    except:
        pass
    
    try:
        cluster_count_df = run_query("MATCH (c:Cluster) RETURN count(c) AS count", limit=1)
        if not cluster_count_df.empty:
            stats["cluster_count"] = cluster_count_df.iloc[0]['count']
    except:
        pass
    
    return stats

stats = get_summary_stats()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Professeurs", stats["prof_count"], "Nombre total de chercheurs")
with col2:
    st.metric("Publications", stats["paper_count"], "Nombre total de publications")
with col3:
    st.metric("Collaborations", stats["collab_count"], "Relations de collaboration")
with col4:
    st.metric("Clusters", stats["cluster_count"], "Groupes thématiques de recherche")

st.header("🔬 Cartographie des Clusters")

def create_cluster_network(selected_clusters):
    """Crée un réseau de clusters optimisé avec pagination"""
    if not selected_clusters:
        return None
    
    # Requête optimisée avec pagination
    query = """
    MATCH (c:Cluster)
    WHERE c.cluster_id IN $clusters
    WITH c, 0 as dummy
    ORDER BY c.cluster_id
    SKIP 0 LIMIT 10
    OPTIONAL MATCH (c)<-[:IN_CLUSTER]-(p:Paper)
    WITH c, p, 0 as dummy
    ORDER BY p.title
    SKIP 0 LIMIT 50
    OPTIONAL MATCH (p)-[:HAS_CONCEPT]->(concept:Concept)
    RETURN c.cluster_id AS cluster, 
           p.title AS paper, 
           concept.name AS concept
    """
    
    data = run_query(query, {'clusters': selected_clusters})
    
    if data.empty:
        return None
    
    # Créer le réseau
    net = Network(height="600px", width="100%", bgcolor="#ffffff", font_color="black")
    
    # Ajouter les clusters
    for cluster in selected_clusters:
        net.add_node(f"Cluster {cluster}", 
                    title=f"Cluster {cluster}",
                    size=25,
                    color="#9b59b6",  # Violet professionnel
                    shape="diamond",
                    font={"size": 14, "face": "arial"})
    
    # Ajouter les papiers et concepts
    for _, row in data.iterrows():
        if row['paper']:
            paper_id = f"Paper: {row['paper']}"
            net.add_node(paper_id, 
                        title=row['paper'], 
                        size=15,
                        color="#3498db",  # Bleu primaire
                        font={"size": 10})
            net.add_edge(f"Cluster {row['cluster']}", paper_id)
        
        if row['concept']:
            concept_id = f"Concept: {row['concept']}"
            net.add_node(concept_id, 
                        title=row['concept'], 
                        size=10,
                        color="#1abc9c",  # Turquoise d'accent
                        font={"size": 8})
            if row['paper']:
                net.add_edge(paper_id, concept_id)
    
    # Générer le fichier HTML
    net.repulsion(node_distance=150, spring_length=200)
    net.save_graph("cluster_network.html")
    return open("cluster_network.html", "r", encoding="utf-8").read()

with st.spinner("Construction du réseau des clusters..."):
    cluster_network_html = create_cluster_network(selected_cluster)

if cluster_network_html:
    st.components.v1.html(cluster_network_html, height=600)
else:
    st.warning("Sélectionnez des clusters pour visualiser le réseau")

# Section 3: Analyse des collaborations optimisée
st.header("🤝 Communautés de Collaboration")

def get_collaboration_network(selected_professors):
    """Récupère le réseau de collaboration avec pagination"""
    if not selected_professors:
        return pd.DataFrame()
    
    # Requête optimisée avec pagination
    query = """
    MATCH (p1:Professor)-[:COLLABORATES_WITH]-(p2:Professor)
    WHERE p1.name IN $professors OR p2.name IN $professors
    RETURN p1.name AS source, p2.name AS target
    LIMIT 500
    """
    return run_query(query, {'professors': selected_professors})

collab_data = get_collaboration_network(selected_prof)

if not collab_data.empty:
    # Créer le graphe NetworkX
    G = nx.Graph()
    for _, row in collab_data.iterrows():
        G.add_edge(row['source'], row['target'])
    
    # Détection de communautés avec Louvain
    if G.number_of_edges() > 0:
        partition = community_louvain.best_partition(G)
    else:
        partition = {}
    
    # Créer la visualisation
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Positionnement des nœuds
    pos = nx.spring_layout(G, seed=42) if G.number_of_nodes() > 0 else {}
    
    # Palette professionnelle moderne
    cmap = plt.cm.viridis  
    
    # Gestion de la division par zéro
    if partition:
        max_comm = max(partition.values()) or 1  # Évite la division par zéro
        # Normaliser les valeurs entre 0 et 1
        node_colors = [cmap(partition[node] / max_comm) for node in G.nodes()]
    else:
        # Cas où il n'y a pas de communauté (graphe vide ou sans arêtes)
        node_colors = ['#3498db'] * len(G.nodes())  # Couleur par défaut
    
    # Tracer les nœuds seulement s'il y a des nœuds
    if G.number_of_nodes() > 0:
        nx.draw_networkx_nodes(
            G, pos, 
            node_size=200,
            node_color=node_colors,
            alpha=0.9,
            edgecolors="#2c3e50",
            linewidths=0.5,
            ax=ax
        )
    
    # Tracer les arêtes seulement s'il y a des arêtes
    if G.number_of_edges() > 0:
        nx.draw_networkx_edges(
            G, pos, 
            alpha=0.15, 
            edge_color="#7f8c8d", 
            width=1.2,
            ax=ax
        )
    
    # Ajouter les labels seulement s'il y a des nœuds
    if G.number_of_nodes() > 0:
        nx.draw_networkx_labels(
            G, pos, 
            font_size=9, 
            font_weight='bold',
            font_color="#2c3e50",
            ax=ax
        )
    
    plt.title("Communautés de Collaboration", fontsize=16, color="#2c3e50")
    plt.axis('off')
    
    # Ajouter une légende de couleur si nécessaire
    if partition and max(partition.values()) > 0:
        sm = plt.cm.ScalarMappable(cmap=cmap, 
                                  norm=plt.Normalize(vmin=min(partition.values()), 
                                  vmax=max(partition.values())))
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax, shrink=0.7)
        cbar.set_label('Intensité de communauté', fontsize=10)
    
    st.pyplot(fig)
    
    # Afficher les statistiques des communautés
    if partition:
        st.subheader("Statistiques des Communautés")
        community_stats = pd.DataFrame.from_dict(partition, orient='index', columns=['Community'])
        community_stats = community_stats.reset_index().rename(columns={'index': 'Professor'})
        comm_counts = community_stats['Community'].value_counts().reset_index()
        comm_counts.columns = ['Communauté', 'Nombre de membres']
        
        st.dataframe(comm_counts, hide_index=True)
    else:
        st.info("Aucune communauté détectée")
else:
    st.info("Sélectionnez des professeurs pour voir leurs collaborations")

# Section 4: Timeline des publications optimisée
st.header("⏳ Chronologie des Publications")

@st.cache_data(ttl=300)
def get_timeline_data(start_year, end_year):
    """Récupère les données de timeline avec agrégation"""
    query = """
    MATCH (p:Paper)
    WHERE p.publication_date >= $start AND p.publication_date <= $end
    WITH p.publication_date AS year, COUNT(p) AS count
    ORDER BY year
    RETURN year, count
    """
    return run_query(query, {'start': str(start_year), 'end': str(end_year)})

timeline_data = get_timeline_data(date_range[0], date_range[1])

if not timeline_data.empty:
    # Créer le graphique
    fig = px.bar(
        timeline_data, 
        x='year', 
        y='count',
        title="Publications par Année",
        labels={'year': 'Année', 'count': 'Nombre de publications'},
        color='count',
        color_continuous_scale='Teal',  # Nouvelle échelle de couleur
        hover_data={'count': ':,f'}
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis_tickangle=-45,
        hovermode="x",
        font={"color": "#2c3e50"},
        title_font_size=20,
        title_x=0.3,
        margin={"t": 60}
    )
    
    fig.update_traces(
        marker_line_color='#2c3e50',
        marker_line_width=1,
        opacity=0.85,
        hovertemplate="<b>Année:</b> %{x}<br><b>Publications:</b> %{y}<extra></extra>"
    )
    
    fig.update_xaxes(
        showgrid=True, 
        gridwidth=0.5, 
        gridcolor='rgba(0,0,0,0.05)'
    )
    
    fig.update_yaxes(
        showgrid=True, 
        gridwidth=0.5, 
        gridcolor='rgba(0,0,0,0.05)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Aucune donnée de publication disponible pour la période sélectionnée")

# Section 5: Exploration détaillée avec requêtes optimisées
st.header("🔍 Exploration Avancée")

tab1, tab2, tab3 = st.tabs(["Professeurs", "Clusters", "Concepts"])

with tab1:
    if professors:
        selected_professor = st.selectbox("Choisir un professeur:", professors, key="prof_select")
        
        if selected_professor:
            with st.spinner("Chargement des données du professeur..."):
                # Collaborations optimisées
                collaborations = run_query("""
                MATCH (p:Professor {name: $name})-[:COLLABORATES_WITH]-(collab)
                RETURN collab.name AS Collaborateur
                LIMIT 50
                """, {'name': selected_professor})
                
                # Publications optimisées
                publications = run_query("""
                MATCH (p:Professor {name: $name})<-[:AUTHORED_BY]-(paper)
                RETURN paper.title AS Titre, 
                       paper.publication_date AS Date,
                       paper.journal AS Journal
                ORDER BY Date DESC
                LIMIT 50
                """, {'name': selected_professor})
                
            col1, col2 = st.columns(2)
            with col1:
                st.subheader(f"Collaborations ({len(collaborations)})")
                st.dataframe(collaborations, hide_index=True)
            
            with col2:
                st.subheader(f"Publications ({len(publications)})")
                st.dataframe(publications, hide_index=True)
    else:
        st.warning("Aucun professeur disponible dans la base de données")

with tab2:
    if clusters:
        if selected_cluster:
            cluster_id = st.selectbox("Choisir un cluster:", selected_cluster, key="cluster_select")
            
            if cluster_id:
                with st.spinner("Chargement des données du cluster..."):
                    # Informations du cluster
                    cluster_info = run_query("""
                    MATCH (c:Cluster {cluster_id: $cluster_id})
                    RETURN c.cluster_id AS ID, 
                           size(c.themes) AS Nombre_de_Thèmes, 
                           c.themes AS Thèmes
                    """, {'cluster_id': cluster_id})
                    
                    # Publications du cluster (limitée)
                    cluster_papers = run_query("""
                    MATCH (c:Cluster {cluster_id: $cluster_id})<-[:IN_CLUSTER]-(p:Paper)
                    RETURN p.title AS Titre, p.publication_date AS Date
                    ORDER BY Date DESC
                    LIMIT 50
                    """, {'cluster_id': cluster_id})
                    
                st.subheader(f"Cluster {cluster_id}")
                st.dataframe(cluster_info, hide_index=True)
                
                st.subheader(f"Publications ({len(cluster_papers)})")
                st.dataframe(cluster_papers, hide_index=True)
    else:
        st.warning("Aucun cluster disponible dans la base de données")

with tab3:
    if concepts:
        selected_concept = st.selectbox("Choisir un concept:", concepts, key="concept_select")
        
        if selected_concept:
            with st.spinner("Chargement des données du concept..."):
                # Publications liées (limitée)
                concept_papers = run_query("""
                MATCH (c:Concept {name: $name})<-[:HAS_CONCEPT]-(p:Paper)
                RETURN p.title AS Titre, 
                       p.publication_date AS Date
                ORDER BY Date DESC
                LIMIT 50
                """, {'name': selected_concept})
                
                # Professeurs associés (limitée)
                concept_professors = run_query("""
                MATCH (c:Concept {name: $name})<-[:HAS_CONCEPT]-(p:Paper)<-[:AUTHORED_BY]-(prof:Professor)
                RETURN DISTINCT prof.name AS Professeur
                LIMIT 50
                """, {'name': selected_concept})
                
            st.subheader(f"Publications sur '{selected_concept}' ({len(concept_papers)})")
            st.dataframe(concept_papers, hide_index=True)
            
            st.subheader(f"Professeurs travaillant sur '{selected_concept}'")
            st.dataframe(concept_professors, hide_index=True)
    else:
        st.warning("Aucun concept disponible dans la base de données")

# Fermer le driver Neo4j à la fin
driver.close()