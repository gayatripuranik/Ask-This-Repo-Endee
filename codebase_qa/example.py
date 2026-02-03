#!/usr/bin/env python3
"""Example usage of the codebase Q&A system."""
from ingestion import IngestionPipeline
from query import CodebaseQA
from config import Config


def example_ingest():
    """Example: Ingest a repository."""
    print("Example: Ingesting a repository")
    print("=" * 50)
    
    # Initialize pipeline
    pipeline = IngestionPipeline()
    
    # Ingest a repository (replace with your repo path)
    repo_path = "../endee"  # Example: ingest the Endee codebase itself
    
    try:
        stats = pipeline.process_repository(repo_path, verbose=True)
        print("\nIngestion completed successfully!")
        print(f"Indexed {stats['vectors_indexed']} chunks")
    except Exception as e:
        print(f"Error: {e}")


def example_query():
    """Example: Query the codebase."""
    print("\nExample: Querying the codebase")
    print("=" * 50)
    
    # Initialize QA system
    qa = CodebaseQA()
    
    # Example questions
    questions = [
        "How does the Endee server handle authentication?",
        "What is the main entry point of the application?",
        "How are vectors stored in Endee?",
    ]
    
    for question in questions:
        print(f"\nQuestion: {question}")
        print("-" * 50)
        
        result = qa.answer_question(question, top_k=3)
        print(result["answer"])
        print()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "ingest":
        example_ingest()
    elif len(sys.argv) > 1 and sys.argv[1] == "query":
        example_query()
    else:
        print("Usage:")
        print("  python example.py ingest  # Ingest a repository")
        print("  python example.py query  # Query the codebase")
