"""Embedding generation module."""
from typing import List, Optional
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from config import Config


class EmbeddingGenerator:
    """Generates embeddings for text chunks."""
    
    def __init__(self, model_name: str = None, use_openai: bool = None):
        """Initialize embedding generator.
        
        Args:
            model_name: Name of the embedding model
            use_openai: Whether to use OpenAI embeddings (if None, uses config)
        """
        self.use_openai = use_openai if use_openai is not None else (
            Config.EMBEDDING_MODEL == "openai"
        )
        
        if self.use_openai:
            if not Config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set in config")
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
            self.model_name = model_name or "text-embedding-ada-002"
            self.dimension = 1536  # OpenAI ada-002 dimension
        else:
            self.model_name = model_name or Config.DEFAULT_EMBEDDING_MODEL
            self.model = SentenceTransformer(self.model_name)
            self.dimension = self.model.get_sentence_embedding_dimension()
    
    def get_dimension(self) -> int:
        """Get the dimension of embeddings."""
        return self.dimension
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text.
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector
        """
        if self.use_openai:
            return self._generate_openai_embedding(text)
        else:
            return self._generate_sentence_transformer_embedding(text)
    
    def generate_embeddings(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
        
        Returns:
            List of embedding vectors
        """
        if self.use_openai:
            return self._generate_openai_embeddings(texts, batch_size)
        else:
            return self._generate_sentence_transformer_embeddings(texts, batch_size)
    
    def _generate_openai_embedding(self, text: str) -> List[float]:
        """Generate embedding using OpenAI API."""
        try:
            response = self.client.embeddings.create(
                model=self.model_name,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating OpenAI embedding: {e}")
            raise
    
    def _generate_openai_embeddings(self, texts: List[str], batch_size: int) -> List[List[float]]:
        """Generate embeddings using OpenAI API in batches."""
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                response = self.client.embeddings.create(
                    model=self.model_name,
                    input=batch
                )
                batch_embeddings = [item.embedding for item in response.data]
                embeddings.extend(batch_embeddings)
            except Exception as e:
                print(f"Error generating OpenAI embeddings for batch: {e}")
                # Fallback: generate one by one
                for text in batch:
                    embeddings.append(self._generate_openai_embedding(text))
        
        return embeddings
    
    def _generate_sentence_transformer_embedding(self, text: str) -> List[float]:
        """Generate embedding using sentence-transformers."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def _generate_sentence_transformer_embeddings(
        self,
        texts: List[str],
        batch_size: int
    ) -> List[List[float]]:
        """Generate embeddings using sentence-transformers in batches."""
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=True
        )
        return embeddings.tolist()
