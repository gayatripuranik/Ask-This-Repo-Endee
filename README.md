# Ask This Repo – Codebase Q&A using Endee

Ask This Repo is an AI-powered system that allows users to ask **natural language questions about a GitHub codebase** and receive **context-aware answers** using **semantic search**.  
It uses **Endee** as the vector database to store and retrieve embeddings efficiently.

This project demonstrates a practical **Retrieval-Augmented Generation (RAG)** workflow applied to **source code understanding**.

---

## Problem Statement

Understanding an unfamiliar codebase is time-consuming and error-prone. Developers often need to:
- Search across many files
- Understand project structure and intent
- Locate specific logic or implementation details

Traditional keyword-based search fails to capture **semantic meaning** and developer intent.

**Goal:**  
Build a system that understands the *meaning* of a codebase and allows users to ask questions such as:
- “What does this project do?”
- “How is authentication implemented?”
- “Where is vector search handled?”

---

## Solution Overview

Ask This Repo works by:

1. Parsing a repository (code + documentation)
2. Chunking files into meaningful units
3. Generating embeddings for each chunk
4. Storing embeddings in **Endee**
5. Performing semantic similarity search for user queries
6. Returning relevant context to answer questions

---

## System Architecture
```
User Question
↓
Embedding Generation
↓
Semantic Search (Endee)
↓
Relevant Code / Docs
↓
Contextual Answer
```

---

## Project Structure
```
ENDEEPROJ/
├── codebase_qa/ # Main application
│ ├── parser.py # Repository parsing
│ ├── chunker.py # Code & documentation chunking
│ ├── embeddings.py # Embedding generation
│ ├── endee_client.py # Endee REST API client
│ ├── document_store.py # Local storage for chunk content
│ ├── ingestion.py # Ingestion pipeline
│ ├── query.py # Semantic search & Q&A logic
│ ├── main.py # CLI entry point
│ ├── config.py # Configuration handling
│ └── requirements.txt
│
├── endee/ # Endee source (dependency)
└── README.md
```


---

## How Endee Is Used

Endee is used as a **standalone vector database service** accessed via a REST API.

### Role of Endee

- Stores vector embeddings of code and documentation chunks
- Performs fast semantic similarity search
- Returns the most relevant chunks for a given query

### Why Endee?

- High-performance vector search
- INT8 quantization for memory efficiency
- CPU-optimized (SIMD + multithreading)
- Open-source and self-hosted
- Simple HTTP-based API

---

## Endee Integration Workflow

### Index Creation

An index is created in Endee based on the embedding model:
  
  ```python
  endee_client.create_index(
      index_name="codebase_index",
      dimension=384,
      space_type="cosine",
      precision="int8"
  )
  ```
  ## Setup Instructions

Ask This Repo can be set up by following these steps:

1. **Clone the repository**

   ```bash
   git clone https://github.com/<your-username>/ask-this-repo-endee.git
   cd ask-this-repo-endee
2. **Start the Endee vector database**

   ```bash
   cd endee
   docker compose up
3. **Install Python dependencies**

   ```bash
   cd codebase_qa
   pip install -r requirements.txt
4. **Configure environment variables**

   ```bash
   touch .env

  ```bash
  ENDEE_BASE_URL=http://localhost:8080
  INDEX_NAME=codebase_index
  EMBEDDING_MODEL=sentence-transformers
  EMBEDDING_DIMENSION=384
  OPENAI_API_KEY=your_api_key_here
  ```

5. **Ingest a repository**

   ```bash
   python main.py ingest /path/to/repository
6. **Query the codebase**

   ```bash
   python main.py query --interactive
   ```
   ```bash
   python main.py query "How does authentication work?"
   ```
7. **Stop the Endee service**
  
   ```bash
   docker compose down
     

