import chromadb
from typing import List, Dict, Any, Optional
from src.config import config
import os

class VectorStore:
    def __init__(self, collection_name: str = "venture_insights"):
        # Ensure the directory exists
        db_path = config.CHROMA_DB_PATH
        if not os.path.exists(db_path):
             os.makedirs(db_path, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]], ids: List[str], embeddings: List[List[float]] = None):
        """
        Adds documents to the store with duplicate checking.
        """
        if not documents:
            return
            
        # Check for existing IDs to avoid duplicates/errors
        try:
            existing = self.collection.get(ids=ids)
            existing_ids = set(existing['ids'])
        except Exception:
            existing_ids = set()
            
        new_indices = [i for i, id in enumerate(ids) if id not in existing_ids]
        
        if not new_indices:
            return

        new_ids = [ids[i] for i in new_indices]
        new_docs = [documents[i] for i in new_indices]
        new_metas = [metadatas[i] for i in new_indices]
        new_embeddings = [embeddings[i] for i in new_indices] if embeddings else None

        self.collection.add(
            documents=new_docs,
            metadatas=new_metas,
            ids=new_ids,
            embeddings=new_embeddings
        )

    def query(self, query_texts: List[str], n_results: int = 5, query_embeddings: List[List[float]] = None):
        return self.collection.query(
            query_texts=query_texts,
            query_embeddings=query_embeddings,
            n_results=n_results
        )
    
    def get_all_embeddings(self):
        """
        Retrieves all embeddings, metadata, and documents for clustering.
        """
        return self.collection.get(include=['embeddings', 'metadatas', 'documents'])
