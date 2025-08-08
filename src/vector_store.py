"""
Vector store module for embedding and indexing document chunks
"""
import chromadb
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from sentence_transformers import SentenceTransformer
from loguru import logger
import json
from pathlib import Path

from config import settings


class VectorStore:
    """Handles vector embeddings and similarity search"""
    
    def __init__(self):
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        self.client = chromadb.PersistentClient(path=str(settings.vector_db_path))
        self.collection = None
        self._setup_collection()
    
    def _setup_collection(self):
        """Setup ChromaDB collection"""
        try:
            self.collection = self.client.get_collection("sec_filings")
        except:
            self.collection = self.client.create_collection(
                name="sec_filings",
                metadata={"description": "SEC filings embeddings"}
            )
    
    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for texts"""
        return self.embedding_model.encode(texts, show_progress_bar=True)
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """Add documents to vector store"""
        if not documents:
            return
        
        # Prepare data for ChromaDB
        ids = []
        texts = []
        metadatas = []
        
        for doc in documents:
            doc_id = f"chunk_{doc['id']}"
            ids.append(doc_id)
            texts.append(doc['chunk_text'])
            
            metadata = {
                'ticker': doc['ticker'],
                'filing_type': doc['filing_type'],
                'filing_date': doc['filing_date'],
                'company_name': doc['company_name'],
                'accession_number': doc.get('accession_number', doc.get('accessionNo', 'Unknown')),
                'section_name': doc['section_name'],
                'chunk_index': doc['chunk_index']
            }
            metadatas.append(metadata)
        
        # Generate embeddings
        embeddings = self.get_embeddings(texts)
        
        # Add to collection
        self.collection.add(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Added {len(documents)} documents to vector store")
    
    def search_similar(self, query: str, n_results: int = None, 
                      filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if n_results is None:
            n_results = settings.top_k_retrieval
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])
        
        # Search
        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=n_results,
            where=filters
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['documents'][0])):
            result = {
                'text': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i],
                'id': results['ids'][0][i]
            }
            formatted_results.append(result)
        
        return formatted_results
    
    def hybrid_search(self, query: str, n_results: int = None,
                     filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Hybrid search combining semantic and keyword search"""
        if n_results is None:
            n_results = settings.top_k_retrieval
        
        # Semantic search
        semantic_results = self.search_similar(query, n_results * 2, filters)
        
        # Keyword search (using ChromaDB's built-in text search)
        keyword_results = self.collection.query(
            query_texts=[query],
            n_results=n_results * 2,
            where=filters
        )
        
        # Combine and rank results
        combined_results = {}
        
        # Add semantic results
        for result in semantic_results:
            doc_id = result['id']
            combined_results[doc_id] = {
                'text': result['text'],
                'metadata': result['metadata'],
                'semantic_score': 1 - result['distance'],  # Convert distance to similarity
                'keyword_score': 0,
                'combined_score': 0
            }
        
        # Add keyword results
        for i, doc_id in enumerate(keyword_results['ids'][0]):
            if doc_id in combined_results:
                combined_results[doc_id]['keyword_score'] = 1
            else:
                combined_results[doc_id] = {
                    'text': keyword_results['documents'][0][i],
                    'metadata': keyword_results['metadatas'][0][i],
                    'semantic_score': 0,
                    'keyword_score': 1,
                    'combined_score': 0
                }
        
        # Calculate combined scores
        for result in combined_results.values():
            result['combined_score'] = (
                0.7 * result['semantic_score'] + 
                0.3 * result['keyword_score']
            )
        
        # Sort by combined score and return top results
        sorted_results = sorted(
            combined_results.values(),
            key=lambda x: x['combined_score'],
            reverse=True
        )
        
        return sorted_results[:n_results]
    
    def build_index_from_parquet(self, parquet_path: str = None):
        """Build vector index from parquet file"""
        if parquet_path is None:
            parquet_path = settings.chunks_dir / "chunks.parquet"
        
        if not Path(parquet_path).exists():
            logger.error(f"Parquet file not found: {parquet_path}")
            return
        
        # Read parquet file
        df = pd.read_parquet(parquet_path)
        logger.info(f"Loaded {len(df)} chunks from {parquet_path}")
        
        # Convert to list of dictionaries
        documents = []
        for _, row in df.iterrows():
            doc = {
                'id': row['id'],
                'chunk_text': row['chunk_text'],
                'section_name': row['section_name'],
                'chunk_index': row['chunk_index'],
                'ticker': row['ticker'],
                'filing_type': row['filing_type'],
                'filing_date': row['filing_date'],
                'company_name': row['company_name'],
                'accession_number': row['accession_number']
            }
            documents.append(doc)
        
        # Add to vector store
        self.add_documents(documents)
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector collection"""
        count = self.collection.count()
        
        # Get unique values for metadata fields
        results = self.collection.get()
        metadatas = results['metadatas']
        
        unique_tickers = set()
        unique_filing_types = set()
        unique_sections = set()
        
        for metadata in metadatas:
            unique_tickers.add(metadata['ticker'])
            unique_filing_types.add(metadata['filing_type'])
            unique_sections.add(metadata['section_name'])
        
        return {
            'total_documents': count,
            'unique_tickers': len(unique_tickers),
            'unique_filing_types': len(unique_filing_types),
            'unique_sections': len(unique_sections),
            'tickers': list(unique_tickers),
            'filing_types': list(unique_filing_types),
            'sections': list(unique_sections)
        }
    
    def delete_collection(self):
        """Delete the collection (for rebuilding)"""
        try:
            self.client.delete_collection("sec_filings")
            logger.info("Deleted existing collection")
        except:
            logger.info("No existing collection to delete")
    
    def rebuild_index(self):
        """Rebuild the entire vector index"""
        logger.info("Rebuilding vector index...")
        
        # Delete existing collection
        self.delete_collection()
        
        # Recreate collection
        self._setup_collection()
        
        # Build from parquet
        self.build_index_from_parquet()
        
        # Get stats
        stats = self.get_collection_stats()
        logger.info(f"Rebuild complete. Stats: {stats}")


if __name__ == "__main__":
    vector_store = VectorStore()
    vector_store.rebuild_index() 