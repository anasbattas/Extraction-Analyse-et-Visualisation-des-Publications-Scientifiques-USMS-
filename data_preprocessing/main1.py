import logging
from datetime import datetime
from typing import Dict, Optional
from pymongo import MongoClient
from tqdm import tqdm

# Import your text preprocessing modules
from text_preprocessing.clean_text import TextCleaner
from text_preprocessing.tokenizer import ScientificTokenizer
from text_preprocessing.lemmatizer import ScientificLemmatizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ResearchPreprocessor:
    def __init__(
        self,
        source_db_name: str = "usms_publications22",
        dest_db_name: str = "usms_publications_processed33",
        mongo_uri: str = "mongodb://localhost:27017/",
        language: str = "english"
    ):
        """
        Preprocess all collections in source_db_name (one collection per professor),
        and store processed documents in dest_db_name.processed_papers.
        
        Args:
            source_db_name: MongoDB database name containing multiple professor collections
            dest_db_name: MongoDB destination database name for processed documents
            mongo_uri: Connection URI for MongoDB
            language: Language used for text preprocessing (cleaning, tokenizing, lemmatizing)
        """
        # Initialize text processing components
        self.cleaner = TextCleaner(language=language)
        self.tokenizer = ScientificTokenizer()
        self.lemmatizer = ScientificLemmatizer()
        
        # MongoDB configuration
        self.mongo_uri = mongo_uri
        self.source_db_name = source_db_name
        self.dest_db_name = dest_db_name
        
        # Establish MongoDB connections
        self._init_databases()

    def _init_databases(self):
        """Initialize MongoDB connections and references to source/dest DBs."""
        try:
            self.client = MongoClient(
                self.mongo_uri,
                connectTimeoutMS=5000,
                socketTimeoutMS=30000
            )
            # Verify connection with ping
            self.client.admin.command('ping')

            # Source DB with multiple professor collections
            self.source_db = self.client[self.source_db_name]
            # Destination DB with a single collection for all processed data
            self.dest_db = self.client[self.dest_db_name]
            self.dest_collection = self.dest_db["processed_papers"]

            logger.info(f"Connected to MongoDB: {self.mongo_uri}")
            logger.info(f"Source DB: {self.source_db_name}")
            logger.info(f"Destination DB: {self.dest_db_name} (collection: processed_papers)")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise

    def _process_document(self, raw_doc: Dict, collection_name: str) -> Optional[Dict]:
        """
        Process a single research paper document from a given professor collection.
        
        Args:
            raw_doc: A single document from the professor's collection
            collection_name: The name of the professor collection (e.g. 'amine_laghrib')
        
        Returns:
            Processed document dict or None if fields are missing.
        """
        try:
            # Extract fields from the original doc
            title = raw_doc.get('titre', '')
            description = raw_doc.get('description', '')

            if not title or not description:
                logger.debug(f"Skipping doc {raw_doc.get('_id')} - missing title or description.")
                return None

            # Clean, tokenize, and lemmatize title and description
            clean_title = self.cleaner.clean(title)
            clean_description = self.cleaner.clean(description)

            tokenized_title = self.tokenizer.tokenize(clean_title)
            tokenized_description = self.tokenizer.tokenize(clean_description)

            lemmatized_title = self.lemmatizer.lemmatize(clean_title)
            lemmatized_description = self.lemmatizer.lemmatize(clean_description)

            # Build processed document
            processed_doc = {
                "_id": raw_doc["_id"],
                "metadata": {
                    "title": clean_title,
                    "authors": raw_doc.get("auteurs", []),
                    "publication_date": raw_doc.get("date_publication", ""),
                    "source": raw_doc.get("source", ""),
                    "journal": raw_doc.get("revue", ""),
                    "professor_collection": collection_name  # track which collection this doc came from
                },
                "content": {
                    "description": clean_description,
                    "title_tokens": tokenized_title,
                    "description_tokens": tokenized_description,
                    "title_lemmas": lemmatized_title,
                    "description_lemmas": lemmatized_description,
                    "word_count_title": len(clean_title.split()),
                    "word_count_description": len(clean_description.split())
                },
                "processing_info": {
                    "processed_at": datetime.utcnow(),
                    "pipeline_version": "1.0"
                }
            }
            return processed_doc
        except Exception as e:
            logger.error(f"Failed to process doc {raw_doc.get('_id')}: {e}")
            return None

    def _process_collection(self, collection_name: str):
        """
        Process all docs in a single professor's collection and store them in destination DB.
        
        Args:
            collection_name: The professor's collection name in the source DB.
        """
        try:
            source_col = self.source_db[collection_name]
            total_docs = source_col.count_documents({})

            if total_docs == 0:
                logger.info(f"No documents in collection '{collection_name}'")
                return

            logger.info(f"Processing {total_docs} docs in collection '{collection_name}'...")

            # Process each doc with a progress bar
            processed_count = 0
            with tqdm(total=total_docs, desc=f"Processing {collection_name}") as pbar:
                cursor = source_col.find()
                for raw_doc in cursor:
                    processed = self._process_document(raw_doc, collection_name)
                    if processed:
                        # Upsert into the single 'processed_papers' collection
                        self.dest_collection.replace_one(
                            {"_id": processed["_id"]},
                            processed,
                            upsert=True
                        )
                        processed_count += 1
                    pbar.update(1)
            
            logger.info(f"Done processing {processed_count}/{total_docs} docs in '{collection_name}'")
        except Exception as e:
            logger.error(f"Could not process collection {collection_name}: {e}")

    def run(self):
        """Iterate over all professor collections in the source DB, process them, and store in dest DB."""
        try:
            # Create indexes on the destination collection for better performance
            self.dest_collection.create_index([("metadata.title", "text")])
            self.dest_collection.create_index([("metadata.authors", 1)])
            self.dest_collection.create_index([("processing_info.processed_at", -1)])

            # List all collections in the source DB (for each professor)
            collections = self.source_db.list_collection_names()
            for coll_name in collections:
                # Skip system collections
                if coll_name.startswith("system."):
                    continue
                self._process_collection(coll_name)

            logger.info("All collections processed successfully.")
        except Exception as e:
            logger.error(f"Pipeline run failed: {e}")
            raise

if __name__ == "__main__":
    # Create the processor for your usms_publications DB
    # and store processed data in usms_publications_processed
    processor = ResearchPreprocessor(
        source_db_name="usms_publications22",
        dest_db_name="usms_publications_processed33",
        mongo_uri="mongodb://localhost:27017/",  # adapt if needed
        language="english"
    )
    processor.run()
