"""Ingestion pipeline for processing and indexing a repository."""
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

from parser import RepositoryParser
from chunker import CodeChunker
from embeddings import EmbeddingGenerator
from endee_client import EndeeClient
from document_store import DocumentStore
from config import Config


class IngestionPipeline:
    """Pipeline for ingesting a repository into Endee."""
    
    def __init__(
        self,
        endee_client: Optional[EndeeClient] = None,
        embedding_generator: Optional[EmbeddingGenerator] = None,
        index_name: Optional[str] = None,
        document_store: Optional[DocumentStore] = None
    ):
        """Initialize ingestion pipeline.
        
        Args:
            endee_client: Endee client instance
            embedding_generator: Embedding generator instance
            index_name: Name of the index to use/create
            document_store: Document store for chunk content
        """
        self.endee_client = endee_client or EndeeClient()
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        self.index_name = index_name or Config.INDEX_NAME
        self.document_store = document_store or DocumentStore()
        
        # Verify Endee connection
        if not self.endee_client.health_check():
            raise ConnectionError(
                f"Endee server at {self.endee_client.base_url} is not accessible. "
                "Please ensure the server is running."
            )
    
    def create_index_if_needed(self) -> bool:
        """Create the index if it doesn't exist."""
        if self.endee_client.index_exists(self.index_name):
            print(f"Index '{self.index_name}' already exists.")
            return True
        
        dimension = self.embedding_generator.get_dimension()
        print(f"Creating index '{self.index_name}' with dimension {dimension}...")
        
        success = self.endee_client.create_index(
            index_name=self.index_name,
            dimension=dimension,
            space_type="cosine",
            precision="int8d"
        )
        
        if success:
            print(f"Index '{self.index_name}' created successfully.")
        else:
            print(f"Failed to create index '{self.index_name}'.")
        
        return success
    
    def process_repository(
        self,
        repo_path: str,
        batch_size: int = 50,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """Process and index a repository.
        
        Args:
            repo_path: Path to the repository
            batch_size: Number of chunks to process in each batch
            verbose: Whether to print progress information
        
        Returns:
            Dictionary with ingestion statistics
        """
        if verbose:
            print(f"Starting ingestion of repository: {repo_path}")
        
        # Step 1: Parse repository
        if verbose:
            print("\n[1/4] Parsing repository...")
        parser = RepositoryParser(repo_path)
        files = parser.parse()
        
        if verbose:
            summary = parser.get_file_summary()
            print(f"  Found {summary['total_files']} files "
                  f"({summary['code_files']} code, {summary['doc_files']} docs)")
        
        # Step 2: Chunk files
        if verbose:
            print("\n[2/4] Chunking files...")
        chunker = CodeChunker()
        all_chunks = []
        
        for file_info in files:
            chunks = chunker.chunk_file(file_info)
            all_chunks.extend(chunks)
        
        if verbose:
            print(f"  Created {len(all_chunks)} chunks")
        
        # Step 3: Generate embeddings
        if verbose:
            print("\n[3/4] Generating embeddings...")
        
        # Extract text content for embedding
        chunk_texts = []
        for chunk in all_chunks:
            # Create a rich text representation for embedding
            text = self._create_chunk_text(chunk)
            chunk_texts.append(text)
        
        # Generate embeddings in batches
        embeddings = self.embedding_generator.generate_embeddings(
            chunk_texts,
            batch_size=batch_size
        )
        
        if verbose:
            print(f"  Generated {len(embeddings)} embeddings")
        
        # Step 4: Index in Endee
        if verbose:
            print("\n[4/4] Indexing in Endee...")
        
        # Create index if needed
        self.create_index_if_needed()
        
        # Prepare vectors for insertion
        vectors = []
        for i, (chunk, embedding) in enumerate(zip(all_chunks, embeddings)):
            # Create unique ID for chunk
            chunk_id = f"{chunk['file_path']}:{chunk.get('chunk_index', i)}"
            
            # Create metadata filter (optional, for filtering by file type, etc.)
            metadata = {
                "file_path": chunk["file_path"],
                "type": chunk["type"],
                "language": chunk.get("language", "unknown"),
                "start_line": chunk.get("start_line", 0)
            }
            
            vector_obj = {
                "id": chunk_id,
                "vector": embedding,
                "filter": json.dumps(metadata)  # Store metadata as filter
            }
            vectors.append(vector_obj)
        
        # Store chunk content in document store
        if verbose:
            print("  Storing chunk content...")
        
        chunks_to_store = {}
        for chunk, vector_obj in zip(all_chunks, vectors):
            chunk_id = vector_obj["id"]
            chunks_to_store[chunk_id] = {
                "content": chunk["content"],
                "file_path": chunk["file_path"],
                "type": chunk["type"],
                "language": chunk.get("language", "unknown"),
                "start_line": chunk.get("start_line", 0)
            }
        
        self.document_store.store_chunks(chunks_to_store)
        
        # Insert vectors in batches
        inserted_count = 0
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            if self.endee_client.insert_vectors(self.index_name, batch):
                inserted_count += len(batch)
                if verbose:
                    print(f"  Inserted {inserted_count}/{len(vectors)} vectors...", end='\r')
        
        if verbose:
            print(f"\n  Successfully indexed {inserted_count} chunks")
        
        # Return statistics
        return {
            "files_processed": len(files),
            "chunks_created": len(all_chunks),
            "vectors_indexed": inserted_count,
            "index_name": self.index_name
        }
    
    def _create_chunk_text(self, chunk: Dict[str, Any]) -> str:
        """Create a text representation of a chunk for embedding.
        
        This includes metadata to help with semantic search.
        """
        parts = []
        
        # Add file path context
        parts.append(f"File: {chunk['file_path']}")
        
        # Add language/type context
        if chunk.get("language"):
            parts.append(f"Language: {chunk['language']}")
        
        if chunk.get("type"):
            parts.append(f"Type: {chunk['type']}")
        
        # Add the actual content
        parts.append("\n" + chunk["content"])
        
        return "\n".join(parts)
    
    def reindex(self, repo_path: str, delete_existing: bool = True) -> Dict[str, Any]:
        """Reindex a repository (delete existing index and create new one).
        
        Args:
            repo_path: Path to the repository
            delete_existing: Whether to delete existing index first
        
        Returns:
            Dictionary with ingestion statistics
        """
        if delete_existing and self.endee_client.index_exists(self.index_name):
            print(f"Deleting existing index '{self.index_name}'...")
            self.endee_client.delete_index(self.index_name)
        
        return self.process_repository(repo_path)
