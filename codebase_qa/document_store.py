"""Simple document store for storing chunk content."""
import json
import pickle
from pathlib import Path
from typing import Dict, Optional, Any


class DocumentStore:
    """Simple key-value store for chunk content."""
    
    def __init__(self, store_path: str = ".codebase_qa_store"):
        """Initialize document store.
        
        Args:
            store_path: Path to store the document database
        """
        self.store_path = Path(store_path)
        self.store_path.mkdir(exist_ok=True)
        self.chunks_file = self.store_path / "chunks.json"
        self.chunks: Dict[str, Dict[str, Any]] = {}
        self._load()
    
    def _load(self):
        """Load chunks from disk."""
        if self.chunks_file.exists():
            try:
                with open(self.chunks_file, 'r', encoding='utf-8') as f:
                    self.chunks = json.load(f)
            except Exception as e:
                print(f"Error loading document store: {e}")
                self.chunks = {}
    
    def _save(self):
        """Save chunks to disk."""
        try:
            with open(self.chunks_file, 'w', encoding='utf-8') as f:
                json.dump(self.chunks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving document store: {e}")
    
    def store_chunk(self, chunk_id: str, chunk_data: Dict[str, Any]):
        """Store a chunk.
        
        Args:
            chunk_id: Unique identifier for the chunk
            chunk_data: Dictionary containing chunk information
        """
        self.chunks[chunk_id] = chunk_data
        self._save()
    
    def store_chunks(self, chunks: Dict[str, Dict[str, Any]]):
        """Store multiple chunks at once.
        
        Args:
            chunks: Dictionary mapping chunk_id to chunk_data
        """
        self.chunks.update(chunks)
        self._save()
    
    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a chunk by ID.
        
        Args:
            chunk_id: Unique identifier for the chunk
        
        Returns:
            Chunk data dictionary or None if not found
        """
        return self.chunks.get(chunk_id)
    
    def get_chunks(self, chunk_ids: list) -> Dict[str, Dict[str, Any]]:
        """Retrieve multiple chunks by IDs.
        
        Args:
            chunk_ids: List of chunk IDs
        
        Returns:
            Dictionary mapping chunk_id to chunk_data
        """
        return {cid: self.chunks.get(cid) for cid in chunk_ids if cid in self.chunks}
    
    def clear(self):
        """Clear all stored chunks."""
        self.chunks = {}
        if self.chunks_file.exists():
            self.chunks_file.unlink()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about stored chunks."""
        return {
            "total_chunks": len(self.chunks),
            "store_path": str(self.store_path)
        }
