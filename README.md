[README.md](https://github.com/user-attachments/files/36410943/README.md)
# USMS Scientific Publications – NLP & Knowledge Graph

![Domain](https://img.shields.io/badge/Domain-Data%20Science-blue)
![NLP](https://img.shields.io/badge/NLP-Information%20Extraction-orange)
![MongoDB](https://img.shields.io/badge/Database-MongoDB-47A248?logo=mongodb&logoColor=white)
![Neo4j](https://img.shields.io/badge/Knowledge%20Graph-Neo4j-4581C3?logo=neo4j&logoColor=white)
![Visualization](https://img.shields.io/badge/Visualization-Interactive%20Dashboard-red)

## Overview

This academic Data Science project focuses on collecting, processing, and analyzing scientific publications associated with Sultan Moulay Slimane University (USMS), Morocco.

The goal is to transform unstructured academic information into structured knowledge using Natural Language Processing (NLP), information extraction, thematic clustering, and graph databases. The system is designed to facilitate the exploration of research topics, scientific collaborations, and emerging research trends within the university.

## Objectives

- Collect scientific publications and metadata from academic data sources.
- Clean and preprocess scientific text for NLP tasks.
- Extract authors, institutions, scientific concepts, research methods, and experimental results.
- Identify relationships between researchers, publications, and scientific concepts.
- Group publications into thematic clusters.
- Store enriched data and represent scientific knowledge in an interactive graph.
- Analyze the evolution of research topics and scientific collaborations over time.

## System Architecture

```mermaid
flowchart TD
    A[Academic Data Sources] --> B[APIs and Web Scraping]
    B --> C[(MongoDB - Raw Publications)]
    C --> D[Text Preprocessing]
    D --> E[NLP and Named Entity Recognition]
    E --> F[Relationship Extraction]
    E --> G[Thematic Clustering]
    F --> H[(Neo4j - Knowledge Graph)]
    G --> H
    H --> I[Interactive Dashboard]
    I --> J[Research Exploration and Trend Analysis]
```

## Data Processing Pipeline

| Stage | Description |
| --- | --- |
| Data collection | Retrieve publications from academic sources such as Google Scholar and Scopus, subject to access availability. |
| Data storage | Store scientific texts and publication metadata in MongoDB. |
| Text preprocessing | Remove noise and stop words, tokenize, lemmatize, and segment text into sentences. |
| Information extraction | Identify authors, institutions, concepts, methods, and experimental results using NLP techniques. |
| Relationship analysis | Identify co-authorship, citations where available, and relationships between scientific concepts. |
| Thematic clustering | Organize scientific publications into research topics. |
| Knowledge graph | Represent entities and relationships in Neo4j. |
| Visualization | Explore publications, collaborations, and research trends through an interactive dashboard. |

## Main Features

- **Advanced publication search:** filter scientific articles by author, keyword, or institution.
- **Scientific concept extraction:** identify key concepts and research themes in a document corpus.
- **Collaboration network analysis:** explore relationships between researchers and institutions.
- **Knowledge graph exploration:** visualize links between authors, papers, concepts, and research clusters.
- **Research trend analysis:** examine the evolution of scientific topics over time.

## Technology Stack

| Component | Technology |
| --- | --- |
| Data collection | Academic APIs and web scraping |
| Document database | MongoDB |
| Text processing | Natural Language Processing (NLP) |
| Entity extraction | Named Entity Recognition (NER) |
| Topic discovery | Thematic clustering |
| Graph database | Neo4j |
| Dashboard | Streamlit or Dash |
| Data visualization | Interactive graphs and research analytics |

## Knowledge Graph Model

The following is an illustrative graph schema derived from the project requirements. Relationship names can be adapted to the repository's actual implementation.

```mermaid
flowchart LR
    A[Author] -->|AUTHORED| P[Publication]
    A -->|COLLABORATES_WITH| B[Author]
    A -->|AFFILIATED_WITH| I[Institution]
    P -->|HAS_CONCEPT| C[Concept]
    P -->|USES_METHOD| M[Method]
    P -->|REPORTS| R[Result]
    P -->|IN_CLUSTER| T[Research Cluster]
    P -->|CITES| Q[Publication]
```

This representation supports research questions such as:

- Which researchers collaborate on scientific publications?
- Which concepts and methods are associated with a particular research topic?
- How do scientific research themes evolve over time?
- Which publications are linked through shared authors, concepts, or citations?

## Publication Data Model

An illustrative MongoDB document structure:

```json
{
  "title": "Scientific publication title",
  "authors": ["Author A", "Author B"],
  "institutions": ["Sultan Moulay Slimane University"],
  "publication_year": null,
  "journal": null,
  "abstract": "Publication abstract",
  "source": null,
  "url": null,
  "concepts": [],
  "methods": [],
  "results": [],
  "research_cluster": null
}
```

## Getting Started

The intended workflow is to configure the academic data sources, initialize MongoDB, run the collection and NLP pipeline, import the enriched entities and relationships into Neo4j, and launch the interactive dashboard.

Exact installation commands, dependencies, configuration variables, and entry points depend on the source code included in this repository. Keep database credentials and API keys outside version control.

## Project Deliverables

The project specifications define the following deliverables:

- Source code for the data collection, NLP, and visualization pipeline.
- A database containing scientific publications and enriched metadata.
- An interactive dashboard for scientific knowledge exploration.
- A technical report describing the methodology and obtained results.

## Data Access and Limitations

- Academic data availability depends on source coverage, API access, and applicable usage restrictions.
- Entity extraction quality depends on the completeness and quality of the available scientific texts.
- Citation and affiliation information may be incomplete.
- The illustrative data and graph schemas above do not represent measured results or verified database records.

## Academic Context

- **Institution:** Sultan Moulay Slimane University (USMS), Morocco
- **Project type:** Academic Data Science project
- **Year:** 2025
- **Reference:** *Cahier des Charges du Projet SD : Articles USMS*, Imad Hafidi, February 5, 2025.

## Keywords

`Data Science` · `Natural Language Processing` · `Named Entity Recognition` · `Web Scraping` · `MongoDB` · `Neo4j` · `Knowledge Graph` · `Scientific Publications` · `Research Analytics` · `Clustering`
