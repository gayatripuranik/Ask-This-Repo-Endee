"""Chunking module for splitting code and documentation into meaningful chunks."""
import re
from typing import List, Dict, Any
from config import Config


class CodeChunker:
    """Chunks code and documentation into meaningful pieces."""
    
    def __init__(
        self,
        max_chunk_size: int = None,
        chunk_overlap: int = None
    ):
        """Initialize chunker.
        
        Args:
            max_chunk_size: Maximum characters per chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.max_chunk_size = max_chunk_size or Config.MAX_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
    
    def chunk_by_functions(
        self,
        content: str,
        file_path: str,
        language: str = None
    ) -> List[Dict[str, Any]]:
        """Chunk code by functions/classes.
        
        Args:
            content: File content
            file_path: Path to the file
            language: Programming language (inferred from extension if not provided)
        
        Returns:
            List of chunks with metadata
        """
        if language is None:
            language = self._infer_language(file_path)
        
        # Try to extract functions/classes based on language
        chunks = []
        
        if language == "python":
            chunks = self._chunk_python(content, file_path)
        elif language in ["javascript", "typescript"]:
            chunks = self._chunk_javascript(content, file_path)
        elif language == "cpp" or language == "c":
            chunks = self._chunk_cpp(content, file_path)
        elif language == "java":
            chunks = self._chunk_java(content, file_path)
        elif language == "go":
            chunks = self._chunk_go(content, file_path)
        elif language == "rust":
            chunks = self._chunk_rust(content, file_path)
        else:
            # Fallback to generic chunking
            chunks = self._chunk_generic(content, file_path)
        
        # If no meaningful chunks found, fall back to generic chunking
        if not chunks:
            chunks = self._chunk_generic(content, file_path)
        
        return chunks
    
    def _infer_language(self, file_path: str) -> str:
        """Infer programming language from file extension."""
        ext = file_path.lower().split('.')[-1] if '.' in file_path else ''
        
        lang_map = {
            'py': 'python',
            'js': 'javascript',
            'jsx': 'javascript',
            'ts': 'typescript',
            'tsx': 'typescript',
            'cpp': 'cpp',
            'cxx': 'cpp',
            'cc': 'cpp',
            'c': 'c',
            'h': 'cpp',
            'hpp': 'cpp',
            'java': 'java',
            'go': 'go',
            'rs': 'rust',
            'rb': 'ruby',
            'php': 'php',
            'swift': 'swift',
            'kt': 'kotlin',
            'scala': 'scala',
            'clj': 'clojure'
        }
        
        return lang_map.get(ext, 'generic')
    
    def _chunk_python(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk Python code by functions and classes."""
        chunks = []
        
        # Pattern to match function and class definitions
        pattern = r'(^((?:def|class|async def)\s+\w+[^\n]*\n(?:(?:\s{4,}|\t).*\n)*))'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "python",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_javascript(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk JavaScript/TypeScript code."""
        chunks = []
        
        # Pattern for functions, classes, and arrow functions
        pattern = r'(^(?:(?:export\s+)?(?:async\s+)?(?:function\s+\w+|const\s+\w+\s*=\s*(?:async\s+)?\([^)]*\)\s*=>|class\s+\w+)[^\n]*\n(?:(?:\s{2,}|\t).*\n)*))'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "javascript",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_cpp(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk C/C++ code."""
        chunks = []
        
        # Pattern for functions and classes
        pattern = r'(^(?:(?:inline\s+)?(?:static\s+)?(?:const\s+)?(?:virtual\s+)?(?:template\s*<[^>]*>\s*)?(?:class|struct|namespace|(?:[\w:<>]+\s+)*\w+\s*\([^)]*\)\s*\{))[^\n]*\n(?:(?:\s{2,}|\t).*\n)*)'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "cpp",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_java(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk Java code."""
        chunks = []
        
        # Pattern for classes and methods
        pattern = r'(^(?:(?:public|private|protected|static|final|abstract)\s+)*(?:class|interface|enum|@\w+\s+)?\w+[^\n]*\n(?:(?:\s{2,}|\t).*\n)*)'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "java",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_go(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk Go code."""
        chunks = []
        
        # Pattern for functions, methods, and types
        pattern = r'(^(?:func\s+(?:\w+\s+)?\w+[^\n]*\n|type\s+\w+[^\n]*\n)(?:(?:\s{4,}|\t).*\n)*)'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "go",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_rust(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk Rust code."""
        chunks = []
        
        # Pattern for functions, structs, impl blocks, and traits
        pattern = r'(^(?:(?:pub\s+)?(?:async\s+)?(?:fn|struct|enum|impl|trait|mod)\s+\w+[^\n]*\n(?:(?:\s{4,}|\t).*\n)*))'
        
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        for i, match in enumerate(matches):
            chunk_content = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            
            chunks.append({
                "content": chunk_content.strip(),
                "file_path": file_path,
                "type": "code",
                "language": "rust",
                "start_line": start_line,
                "chunk_index": i
            })
        
        return chunks
    
    def _chunk_generic(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Generic chunking by size with overlap."""
        chunks = []
        
        if len(content) <= self.max_chunk_size:
            return [{
                "content": content,
                "file_path": file_path,
                "type": "code",
                "language": "generic",
                "start_line": 1,
                "chunk_index": 0
            }]
        
        # Split by lines first
        lines = content.split('\n')
        current_chunk = []
        current_size = 0
        chunk_index = 0
        
        for i, line in enumerate(lines):
            line_size = len(line) + 1  # +1 for newline
            
            if current_size + line_size > self.max_chunk_size and current_chunk:
                # Save current chunk
                chunk_content = '\n'.join(current_chunk)
                chunks.append({
                    "content": chunk_content,
                    "file_path": file_path,
                    "type": "code",
                    "language": "generic",
                    "start_line": i - len(current_chunk) + 1,
                    "chunk_index": chunk_index
                })
                chunk_index += 1
                
                # Start new chunk with overlap
                overlap_lines = []
                overlap_size = 0
                for j in range(len(current_chunk) - 1, -1, -1):
                    line_to_add = current_chunk[j]
                    if overlap_size + len(line_to_add) <= self.chunk_overlap:
                        overlap_lines.insert(0, line_to_add)
                        overlap_size += len(line_to_add) + 1
                    else:
                        break
                
                current_chunk = overlap_lines
                current_size = overlap_size
            
            current_chunk.append(line)
            current_size += line_size
        
        # Add remaining chunk
        if current_chunk:
            chunk_content = '\n'.join(current_chunk)
            chunks.append({
                "content": chunk_content,
                "file_path": file_path,
                "type": "code",
                "language": "generic",
                "start_line": len(lines) - len(current_chunk) + 1,
                "chunk_index": chunk_index
            })
        
        return chunks
    
    def chunk_documentation(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        """Chunk documentation files (markdown, etc.)."""
        chunks = []
        
        # For markdown, try to chunk by headers
        if file_path.endswith('.md'):
            # Split by markdown headers
            pattern = r'(^#+\s+[^\n]+\n(?:(?:[^\n]+\n)*?)(?=\n#+|\Z))'
            matches = list(re.finditer(pattern, content, re.MULTILINE | re.DOTALL))
            
            if matches:
                for i, match in enumerate(matches):
                    chunk_content = match.group(1).strip()
                    start_line = content[:match.start()].count('\n') + 1
                    
                    chunks.append({
                        "content": chunk_content,
                        "file_path": file_path,
                        "type": "documentation",
                        "language": "markdown",
                        "start_line": start_line,
                        "chunk_index": i
                    })
        
        # If no header-based chunks or not markdown, use generic chunking
        if not chunks:
            chunks = self._chunk_generic(content, file_path)
            # Update type to documentation
            for chunk in chunks:
                chunk["type"] = "documentation"
        
        return chunks
    
    def chunk_file(self, file_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Chunk a file based on its type.
        
        Args:
            file_info: File information dictionary from parser
        
        Returns:
            List of chunks with metadata
        """
        content = file_info["content"]
        file_path = file_info["path"]
        file_type = file_info["type"]
        
        if file_type == "documentation":
            return self.chunk_documentation(content, file_path)
        else:
            return self.chunk_by_functions(content, file_path)
