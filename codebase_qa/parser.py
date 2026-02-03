"""Repository parser for extracting code and documentation."""
import os
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import mimetypes


class RepositoryParser:
    """Parses a GitHub repository to extract code and documentation."""
    
    # File extensions to include
    CODE_EXTENSIONS = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h', '.hpp',
        '.go', '.rs', '.rb', '.php', '.swift', '.kt', '.scala', '.clj', '.sh',
        '.yaml', '.yml', '.json', '.xml', '.toml', '.ini', '.cfg', '.conf'
    }
    
    # Documentation files
    DOC_FILES = {
        'README.md', 'README.txt', 'README.rst', 'README',
        'CHANGELOG.md', 'CHANGELOG.txt',
        'LICENSE', 'LICENSE.txt', 'LICENSE.md',
        'CONTRIBUTING.md', 'CONTRIBUTING.txt',
        'docs', 'documentation'
    }
    
    # Directories to ignore
    IGNORE_DIRS = {
        '.git', '.svn', '.hg', '__pycache__', 'node_modules', '.venv', 'venv',
        'env', '.env', 'build', 'dist', '.pytest_cache', '.mypy_cache',
        'target', 'bin', 'obj', '.idea', '.vscode', '.vs', '.DS_Store',
        'vendor', 'third_party', 'third-party', 'external'
    }
    
    # Files to ignore
    IGNORE_FILES = {
        '.gitignore', '.gitattributes', '.DS_Store', '.editorconfig'
    }
    
    def __init__(self, repo_path: str):
        """Initialize parser with repository path.
        
        Args:
            repo_path: Path to the cloned repository
        """
        self.repo_path = Path(repo_path)
        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")
    
    def should_ignore(self, path: Path) -> bool:
        """Check if a path should be ignored."""
        # Resolve relative paths and get relative path from repo root
        try:
            # Get path relative to repo root
            rel_path = path.relative_to(self.repo_path)
        except ValueError:
            # Path is not under repo root, ignore it
            return True
        
        # Check if any part of the relative path is in ignore dirs
        parts = rel_path.parts
        for part in parts:
            if part in self.IGNORE_DIRS:
                return True
            # Only ignore hidden dirs/files (starting with .) but not parent dirs (..)
            if part.startswith('.') and part != '..':
                return True
        
        # Check if file is in ignore list
        if path.name in self.IGNORE_FILES:
            return True
        
        return False
    
    def is_code_file(self, path: Path) -> bool:
        """Check if file is a code file."""
        return path.suffix in self.CODE_EXTENSIONS
    
    def is_doc_file(self, path: Path) -> bool:
        """Check if file is a documentation file."""
        name = path.name.lower()
        return name in {d.lower() for d in self.DOC_FILES} or name.endswith('.md')
    
    def read_file_content(self, file_path: Path) -> Optional[str]:
        """Read file content, handling encoding issues."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return None
    
    def extract_file_info(self, file_path: Path) -> Optional[Dict[str, any]]:
        """Extract information from a file.
        
        Returns:
            Dictionary with file metadata and content, or None if file should be skipped
        """
        if self.should_ignore(file_path):
            return None
        
        relative_path = file_path.relative_to(self.repo_path)
        content = self.read_file_content(file_path)
        
        if content is None:
            return None
        
        # Determine file type
        file_type = "code"
        if self.is_doc_file(file_path):
            file_type = "documentation"
        elif not self.is_code_file(file_path):
            # Skip non-code, non-doc files
            return None
        
        return {
            "path": str(relative_path),
            "absolute_path": str(file_path),
            "content": content,
            "type": file_type,
            "extension": file_path.suffix,
            "size": len(content),
            "lines": content.count('\n') + 1
        }
    
    def parse(self) -> List[Dict[str, any]]:
        """Parse the entire repository.
        
        Returns:
            List of file information dictionaries
        """
        files = []
        
        # Walk through repository
        for root, dirs, filenames in os.walk(self.repo_path):
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS and not d.startswith('.')]
            
            root_path = Path(root)
            
            for filename in filenames:
                file_path = root_path / filename
                
                if self.should_ignore(file_path):
                    continue
                
                file_info = self.extract_file_info(file_path)
                if file_info:
                    files.append(file_info)
        
        return files
    
    def get_file_summary(self) -> Dict[str, int]:
        """Get summary statistics about parsed files."""
        files = self.parse()
        
        summary = {
            "total_files": len(files),
            "code_files": sum(1 for f in files if f["type"] == "code"),
            "doc_files": sum(1 for f in files if f["type"] == "documentation"),
            "total_lines": sum(f["lines"] for f in files),
            "total_size": sum(f["size"] for f in files)
        }
        
        return summary
