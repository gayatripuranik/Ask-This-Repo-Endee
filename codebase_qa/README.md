# Codebase Q&A System with Endee

An AI-powered system that understands GitHub codebases and answers natural language questions about them using **Endee** as the vector database.

## Overview

This system provides an end-to-end solution for:
- **Parsing** repositories to extract code and documentation
- **Chunking** content into meaningful pieces (by functions, classes, documentation sections)
- **Generating embeddings** for semantic search
- **Storing** vectors in Endee
- **Answering questions** using semantic similarity search

## Architecture

The system is modular and consists of:

```
codebase_qa/
├── config.py              # Configuration management
├── parser.py              # Repository parsing
├── chunker.py             # Code/documentation chunking
├── embeddings.py          # Embedding generation
├── endee_client.py        # Endee vector database client
├── document_store.py      # Chunk content storage
├── ingestion.py           # Ingestion pipeline
├── query.py               # Query and retrieval system
├── main.py                # CLI interface
└── requirements.txt       # Python dependencies
```

## Prerequisites

1. **Endee Server**: You need a running Endee instance. See the [Endee README](../endee/README.md) for setup instructions.

2. **Python 3.8+**: The system requires Python 3.8 or higher.

3. **Dependencies**: Install Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### 1. Start Endee Server

First, ensure Endee is running. You can use Docker:

```bash
cd endee
docker-compose up
```

Or run it directly (see [Endee README](../endee/README.md) for build instructions).

By default, Endee runs on `http://localhost:8080`.

### 2. Configure the System

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Endee Configuration
ENDEE_BASE_URL=http://localhost:8080
ENDEE_AUTH_TOKEN=  # Optional, if Endee requires authentication

# Embedding Model
EMBEDDING_MODEL=sentence-transformers  # or 'openai'
OPENAI_API_KEY=  # Required if using OpenAI embeddings

# Index Configuration
INDEX_NAME=codebase_index
EMBEDDING_DIMENSION=384  # For sentence-transformers (all-MiniLM-L6-v2)
```

### 3. Ingest a Repository

Clone or use a local repository, then ingest it:

```bash
python main.py ingest /path/to/repository
```

This will:
- Parse all code and documentation files
- Chunk them into meaningful pieces
- Generate embeddings
- Store vectors in Endee
- Save chunk content in a local document store

### 4. Query the Codebase

**Interactive mode:**
```bash
python main.py query --interactive
```

**Single question:**
```bash
python main.py query "How does authentication work?"
```

**With verbose output:**
```bash
python main.py query "How does authentication work?" --verbose
```

## How Endee is Used

### Index Creation

The system creates a vector index in Endee with:
- **Dimension**: Based on the embedding model (384 for `all-MiniLM-L6-v2`, 1536 for OpenAI)
- **Space Type**: `cosine` (for semantic similarity)
- **Precision**: `int8` (quantized for efficiency)

```python
endee_client.create_index(
    index_name="codebase_index",
    dimension=384,
    space_type="cosine",
    precision="int8"
)
```

### Vector Storage

Each code/documentation chunk is:
1. **Embedded** into a vector
2. **Stored** in Endee with:
   - Unique ID: `{file_path}:{chunk_index}`
   - Vector: The embedding
   - Metadata filter: File path, type, language, line number

```python
vector_obj = {
    "id": "src/main.py:0",
    "vector": [0.123, -0.456, ...],  # 384-dimensional vector
    "filter": json.dumps({
        "file_path": "src/main.py",
        "type": "code",
        "language": "python",
        "start_line": 10
    })
}
endee_client.insert_vectors("codebase_index", [vector_obj])
```

### Semantic Search

When querying, the system:
1. **Embeds** the question into a vector
2. **Searches** Endee for similar vectors using cosine similarity
3. **Retrieves** top-k most relevant chunks
4. **Returns** results with metadata

```python
query_embedding = embedding_generator.generate_embedding("How does auth work?")
results = endee_client.search(
    index_name="codebase_index",
    query_vector=query_embedding,
    k=5  # Top 5 results
)
```

### Why Endee?

- **High Performance**: Optimized for fast vector search
- **Quantization**: INT8 quantization reduces memory usage
- **Scalability**: Handles large codebases efficiently
- **Open Source**: No vendor lock-in
- **Simple API**: RESTful interface, easy to integrate

## Module Details

### Parser (`parser.py`)

Extracts code and documentation from repositories:
- Supports multiple languages (Python, JavaScript, C++, Java, Go, Rust, etc.)
- Handles markdown documentation
- Ignores build artifacts, dependencies, and hidden files
- Preserves file structure and metadata

### Chunker (`chunker.py`)

Intelligently chunks content:
- **Code**: By functions, classes, and logical blocks
- **Documentation**: By markdown headers and sections
- **Fallback**: Generic size-based chunking with overlap
- Language-specific patterns for better chunking

### Embeddings (`embeddings.py`)

Generates embeddings using:
- **Sentence Transformers** (default): `all-MiniLM-L6-v2` (384 dims)
- **OpenAI**: `text-embedding-ada-002` (1536 dims)
- Batch processing for efficiency

### Endee Client (`endee_client.py`)

Python client for Endee API:
- Index management (create, list, delete)
- Vector insertion
- Semantic search
- MessagePack response handling

### Document Store (`document_store.py`)

Simple key-value store for chunk content:
- Maps chunk IDs to content
- JSON-based persistence
- Enables content retrieval after search

### Ingestion Pipeline (`ingestion.py`)

Orchestrates the full ingestion process:
1. Parse repository
2. Chunk files
3. Generate embeddings
4. Store in Endee
5. Save content in document store

### Query System (`query.py`)

Handles question answering:
1. Embed question
2. Search Endee
3. Retrieve relevant chunks
4. Generate answer (simple implementation)
5. Return context

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENDEE_BASE_URL` | Endee server URL | `http://localhost:8080` |
| `ENDEE_AUTH_TOKEN` | Authentication token (optional) | - |
| `EMBEDDING_MODEL` | Embedding model type | `sentence-transformers` |
| `OPENAI_API_KEY` | OpenAI API key (if using OpenAI) | - |
| `INDEX_NAME` | Endee index name | `codebase_index` |
| `EMBEDDING_DIMENSION` | Vector dimension | `384` |

### Code Configuration

Edit `config.py` to adjust:
- Chunk size and overlap
- Top-k retrieval count
- Default embedding model

## Usage Examples

### Ingest a Repository

```bash
# Basic ingestion
python main.py ingest ./my-repo

# With custom batch size
python main.py ingest ./my-repo --batch-size 100
```

### Query Examples

```bash
# Interactive mode
python main.py query --interactive

# Single question
python main.py query "What is the main entry point?"

# With more context
python main.py query "How does error handling work?" --top-k 10 --verbose

# Filter by type
# (Modify query.py to add filter_by_type parameter)
```

### Check Health

```bash
python main.py health
```

### View Statistics

```bash
python main.py stats
```

## Advanced Usage

### Custom Embedding Models

To use a different sentence-transformers model:

```python
from embeddings import EmbeddingGenerator

generator = EmbeddingGenerator(
    model_name="sentence-transformers/all-mpnet-base-v2"  # 768 dimensions
)
```

Update `EMBEDDING_DIMENSION` in config accordingly.

### Filtering Results

The system supports filtering by:
- File type (code/documentation)
- Programming language
- Custom metadata

Modify `query.py` to add filter parameters.

### Reindexing

To reindex a repository (delete and recreate):

```python
from ingestion import IngestionPipeline

pipeline = IngestionPipeline()
pipeline.reindex("/path/to/repo", delete_existing=True)
```

## Limitations and Future Improvements

### Current Limitations

1. **Simple Answer Generation**: The answer generation is basic. For production, integrate with an LLM (GPT-4, Claude, etc.) to generate grounded answers.

2. **No Incremental Updates**: Reindexing requires full re-ingestion. Future: support incremental updates.

3. **Local Document Store**: Chunk content is stored locally. For distributed systems, use a proper database.

4. **Limited Language Support**: Chunking patterns cover common languages. More languages can be added.

### Future Enhancements

- [ ] LLM integration for answer generation
- [ ] Incremental indexing
- [ ] Multi-repository support
- [ ] Web UI
- [ ] Better code understanding (AST parsing)
- [ ] Cross-reference tracking
- [ ] Code change detection

## Troubleshooting

### Endee Connection Issues

```bash
# Check if Endee is running
python main.py health

# Verify URL in .env
echo $ENDEE_BASE_URL
```

### Embedding Generation Errors

- **OpenAI**: Ensure `OPENAI_API_KEY` is set
- **Sentence Transformers**: First run downloads the model (may take time)

### Index Not Found

Ensure you've ingested a repository before querying:
```bash
python main.py ingest /path/to/repo
```

### Memory Issues

- Reduce `batch_size` in ingestion
- Use a smaller embedding model
- Process repositories in parts

## Contributing

This is a prototype system. Contributions welcome for:
- Additional language support
- Better chunking strategies
- LLM integration
- Performance optimizations

## License

See the main project license.

## References

- [Endee Documentation](https://docs.endee.io)
- [Sentence Transformers](https://www.sbert.net/)
- [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings)
