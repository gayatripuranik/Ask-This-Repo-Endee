#!/usr/bin/env python3
"""Main CLI interface for codebase Q&A system."""
import argparse
import sys
from pathlib import Path

from ingestion import IngestionPipeline
from query import CodebaseQA
from config import Config
from endee_client import EndeeClient


def cmd_ingest(args):
    """Ingest a repository into Endee."""
    repo_path = Path(args.repo_path)
    if not repo_path.exists():
        print(f"Error: Repository path does not exist: {repo_path}")
        sys.exit(1)
    
    print(f"Ingesting repository: {repo_path}")
    print(f"Endee server: {Config.ENDEE_BASE_URL}")
    print(f"Index name: {Config.INDEX_NAME}\n")
    
    try:
        pipeline = IngestionPipeline()
        stats = pipeline.process_repository(
            str(repo_path),
            batch_size=args.batch_size,
            verbose=True
        )
        
        print("\n" + "="*50)
        print("Ingestion Complete!")
        print("="*50)
        print(f"Files processed: {stats['files_processed']}")
        print(f"Chunks created: {stats['chunks_created']}")
        print(f"Vectors indexed: {stats['vectors_indexed']}")
        print(f"Index name: {stats['index_name']}")
        
    except Exception as e:
        print(f"Error during ingestion: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def cmd_query(args):
    """Query the codebase."""
    print(f"Querying codebase...")
    print(f"Endee server: {Config.ENDEE_BASE_URL}")
    print(f"Index name: {Config.INDEX_NAME}\n")
    
    try:
        qa = CodebaseQA()
        
        if args.interactive:
            print("Interactive mode. Type 'exit' or 'quit' to stop.\n")
            while True:
                try:
                    question = input("Question: ").strip()
                    if question.lower() in ['exit', 'quit', 'q']:
                        break
                    if not question:
                        continue
                    
                    result = qa.answer_question(question, top_k=args.top_k)
                    print("\n" + "="*50)
                    print("Answer:")
                    print("="*50)
                    print(result["answer"])
                    
                    if args.verbose and result.get("context"):
                        print("\n" + "="*50)
                        print("Relevant Context:")
                        print("="*50)
                        for i, chunk in enumerate(result["context"][:args.top_k], 1):
                            print(f"\n[{i}] {chunk['file_path']}")
                            if chunk.get('start_line'):
                                print(f"    Line {chunk['start_line']}")
                            print(f"    Distance: {chunk.get('distance', 0):.4f}")
                            if chunk.get('content'):
                                content = chunk['content'][:300]
                                if len(chunk['content']) > 300:
                                    content += "..."
                                print(f"    Content:\n    {content}")
                    print()
                    
                except KeyboardInterrupt:
                    print("\nExiting...")
                    break
                except Exception as e:
                    print(f"Error: {e}")
        else:
            if not args.question:
                print("Error: Question required in non-interactive mode")
                sys.exit(1)
            
            result = qa.answer_question(args.question, top_k=args.top_k)
            print("\n" + "="*50)
            print("Answer:")
            print("="*50)
            print(result["answer"])
            
            if args.verbose and result.get("context"):
                print("\n" + "="*50)
                print("Relevant Context:")
                print("="*50)
                for i, chunk in enumerate(result["context"][:args.top_k], 1):
                    print(f"\n[{i}] {chunk['file_path']}")
                    if chunk.get('start_line'):
                        print(f"    Line {chunk['start_line']}")
                    print(f"    Distance: {chunk.get('distance', 0):.4f}")
                    if chunk.get('content'):
                        content = chunk['content'][:300]
                        if len(chunk['content']) > 300:
                            content += "..."
                        print(f"    Content:\n    {content}")
        
    except ValueError as e:
        # User-facing validation errors - show clean message without traceback
        print(f"\n{e}")
        sys.exit(1)
    except Exception as e:
        # Unexpected errors - show error and traceback for debugging
        print(f"Error during query: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def cmd_stats(args):
    """Show statistics about the indexed codebase."""
    try:
        qa = CodebaseQA()
        stats = qa.get_index_stats()
        
        print("Index Statistics:")
        print("="*50)
        if stats:
            for key, value in stats.items():
                print(f"{key}: {value}")
        else:
            print("No statistics available")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def cmd_health(args):
    """Check Endee server health."""
    client = EndeeClient()
    if client.health_check():
        print("✓ Endee server is healthy")
        print(f"  URL: {client.base_url}")
    else:
        print("✗ Endee server is not accessible")
        print(f"  URL: {client.base_url}")
        print("\nPlease ensure Endee is running:")
        print("  1. Start Endee server (see README)")
        print("  2. Check ENDEE_BASE_URL in config")
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Codebase Q&A System using Endee",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Ingest a repository
  python main.py ingest /path/to/repo

  # Query interactively
  python main.py query --interactive

  # Query with a specific question
  python main.py query "How does authentication work?"

  # Check server health
  python main.py health
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Ingest command
    ingest_parser = subparsers.add_parser('ingest', help='Ingest a repository')
    ingest_parser.add_argument('repo_path', help='Path to the repository')
    ingest_parser.add_argument('--batch-size', type=int, default=50,
                              help='Batch size for processing (default: 50)')
    ingest_parser.set_defaults(func=cmd_ingest)
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query the codebase')
    query_parser.add_argument('question', nargs='?', help='Question to ask')
    query_parser.add_argument('--interactive', '-i', action='store_true',
                             help='Interactive mode')
    query_parser.add_argument('--top-k', type=int, default=5,
                             help='Number of results to retrieve (default: 5)')
    query_parser.add_argument('--verbose', '-v', action='store_true',
                             help='Show detailed context')
    query_parser.set_defaults(func=cmd_query)
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show index statistics')
    stats_parser.set_defaults(func=cmd_stats)
    
    # Health command
    health_parser = subparsers.add_parser('health', help='Check Endee server health')
    health_parser.set_defaults(func=cmd_health)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == '__main__':
    main()
