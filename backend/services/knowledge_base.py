"""
Qdrant Vector Database Service
Handles knowledge base storage and retrieval.
"""

import os
from typing import List, Dict, Any, Optional
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, 
    Filter, FieldCondition, MatchValue
)
import boto3

from config import get_settings

settings = get_settings()


class KnowledgeBaseService:
    """Service for managing knowledge base in Qdrant"""
    
    def __init__(self):
        self.client: Optional[QdrantClient] = None
        self.collection_name = settings.qdrant_collection_name
        self.embedding_dimension = 1024  # Amazon Titan embedding dimension
        self.bedrock_client = None
    
    async def connect(self):
        """Initialize Qdrant and Bedrock clients"""
        # Connect to Qdrant
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            api_key=settings.qdrant_api_key if settings.qdrant_api_key else None
        )
        
        # Initialize Bedrock client for embeddings
        self.bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )
        
        # Create collection if it doesn't exist
        await self._ensure_collection()
    
    async def _ensure_collection(self):
        """Ensure the collection exists"""
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]
        
        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.embedding_dimension,
                    distance=Distance.COSINE
                )
            )
    
    def _get_embedding(self, text: str) -> List[float]:
        """Get embedding for text using Amazon Titan"""
        import json
        
        response = self.bedrock_client.invoke_model(
            modelId="amazon.titan-embed-text-v1",
            contentType="application/json",
            accept="application/json",
            body=json.dumps({"inputText": text})
        )
        
        response_body = json.loads(response["body"].read())
        return response_body["embedding"]
    
    async def add_document(
        self,
        title: str,
        content: str,
        category: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add a document to the knowledge base.
        
        Args:
            title: Document title
            content: Document content
            category: Document category
            metadata: Additional metadata
            
        Returns:
            Document ID
        """
        doc_id = str(uuid.uuid4())
        
        # Get embedding for content
        combined_text = f"{title}\n\n{content}"
        embedding = self._get_embedding(combined_text)
        
        # Create point
        point = PointStruct(
            id=doc_id,
            vector=embedding,
            payload={
                "title": title,
                "content": content,
                "category": category,
                "metadata": metadata or {}
            }
        )
        
        # Upsert to Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=[point]
        )
        
        return doc_id
    
    async def search(
        self,
        query: str,
        category: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search the knowledge base.
        
        Args:
            query: Search query
            category: Optional category filter
            limit: Maximum results
            
        Returns:
            List of matching documents
        """
        # Get query embedding
        query_embedding = self._get_embedding(query)
        
        # Build filter if category specified
        query_filter = None
        if category:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="category",
                        match=MatchValue(value=category)
                    )
                ]
            )
        
        # Search
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            query_filter=query_filter,
            limit=limit
        )
        
        # Format results
        return [
            {
                "id": str(result.id),
                "score": result.score,
                "title": result.payload.get("title"),
                "content": result.payload.get("content"),
                "category": result.payload.get("category"),
                "metadata": result.payload.get("metadata", {})
            }
            for result in results
        ]
    
    async def get_relevant_context(
        self,
        query: str,
        specialist_type: str,
        limit: int = 3
    ) -> str:
        """
        Get relevant context for a specialist agent.
        
        Args:
            query: Customer query
            specialist_type: Type of specialist
            limit: Maximum documents
            
        Returns:
            Formatted context string
        """
        # Map specialist to categories
        specialist_categories = {
            "account": "account_management",
            "transaction": "transactions",
            "fraud": "fraud_prevention",
            "investment": "investment",
            "loan": "loans",
            "insurance": "insurance",
            "technical": "technical_support",
            "billing": "billing",
            "compliance": "compliance"
        }
        
        category = specialist_categories.get(specialist_type)
        
        results = await self.search(query, category=category, limit=limit)
        
        if not results:
            return ""
        
        context_parts = ["Relevant Knowledge Base Information:"]
        for i, doc in enumerate(results, 1):
            context_parts.append(f"\n{i}. {doc['title']}")
            context_parts.append(f"   {doc['content'][:500]}...")
        
        return "\n".join(context_parts)
    
    async def delete_document(self, doc_id: str):
        """Delete a document from the knowledge base"""
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=[doc_id]
        )
    
    async def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        collection_info = self.client.get_collection(self.collection_name)
        return {
            "name": self.collection_name,
            "vectors_count": collection_info.vectors_count,
            "points_count": collection_info.points_count,
            "status": collection_info.status.value
        }


# Singleton instance
_knowledge_base: Optional[KnowledgeBaseService] = None


async def get_knowledge_base() -> KnowledgeBaseService:
    """Get or create knowledge base service singleton"""
    global _knowledge_base
    if _knowledge_base is None:
        _knowledge_base = KnowledgeBaseService()
        await _knowledge_base.connect()
    return _knowledge_base
