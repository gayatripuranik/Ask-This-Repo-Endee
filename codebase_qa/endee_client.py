"""Client for interacting with Endee vector database."""
import requests
import json
import msgpack
from typing import List, Dict, Optional, Any
from config import Config


class EndeeClient:
    """Client for Endee vector database operations."""
    
    def __init__(self, base_url: str = None, auth_token: str = None):
        self.base_url = base_url or Config.ENDEE_BASE_URL
        self.auth_token = auth_token or Config.ENDEE_AUTH_TOKEN
        self._headers = Config.get_headers()
    
    def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        data: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> requests.Response:
        """Make an HTTP request to Endee API."""
        url = f"{self.base_url}{endpoint}"
        headers = self._headers.copy()
        
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, params=params)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        return response
    
    def health_check(self) -> bool:
        """Check if Endee server is healthy."""
        try:
            response = requests.get(f"{self.base_url}/api/v1/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def create_index(
        self,
        index_name: str,
        dimension: int,
        space_type: str = "cosine",
        precision: str = "int8d",
        **kwargs
    ) -> bool:
        """Create a new index in Endee.
        
        Args:
            index_name: Name of the index
            dimension: Vector dimension
            space_type: Distance metric ('cosine', 'l2', 'ip')
            precision: Quantization level ('int8d', 'int16d', 'float16', 'float32', 'binary')
            **kwargs: Additional index parameters (M, ef_con, etc.)
        """
        # Map common precision names to Endee format
        precision_map = {
            "int8": "int8d",
            "int16": "int16d",
            "int8d": "int8d",
            "int16d": "int16d",
            "float16": "float16",
            "float32": "float32",
            "binary": "binary"
        }
        endee_precision = precision_map.get(precision.lower(), precision)
        
        payload = {
            "index_name": index_name,
            "dim": dimension,
            "space_type": space_type,
            "precision": endee_precision,
            **kwargs
        }
        
        try:
            response = self._make_request("POST", "/api/v1/index/create", data=payload)
            return response.status_code == 200
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 409:
                # Index already exists
                return True
            # Show the actual error message from Endee
            try:
                error_data = e.response.json()
                error_msg = error_data.get("error", str(e))
                raise requests.exceptions.HTTPError(
                    f"{e.response.status_code} Error: {error_msg}",
                    response=e.response
                )
            except (ValueError, KeyError):
                # If response isn't JSON, use the original error
                raise
    
    def list_indexes(self) -> List[str]:
        """List all available index names.
        
        Returns:
            List of index names
        """
        try:
            response = self._make_request("GET", "/api/v1/index/list")
            data = response.json()
            indexes = data.get("indexes", [])
            return [idx["name"] for idx in indexes]
        except Exception:
            return []
    
    def index_exists(self, index_name: str) -> bool:
        """Check if an index exists."""
        try:
            response = self._make_request("GET", "/api/v1/index/list")
            data = response.json()
            indexes = data.get("indexes", [])
            return any(idx["name"] == index_name for idx in indexes)
        except Exception:
            return False
    
    def insert_vectors(
        self,
        index_name: str,
        vectors: List[Dict[str, Any]]
    ) -> bool:
        """Insert vectors into an index.
        
        Args:
            index_name: Name of the index
            vectors: List of vector objects with 'id', 'vector', and optional 'filter'
        """
        endpoint = f"/api/v1/index/{index_name}/vector/insert"
        
        # If single vector, wrap in list
        if not isinstance(vectors, list):
            vectors = [vectors]
        
        try:
            response = self._make_request("POST", endpoint, data=vectors)
            return response.status_code == 200
        except Exception as e:
            print(f"Error inserting vectors: {e}")
            return False
    
    def search(
        self,
        index_name: str,
        query_vector: List[float],
        k: int = 5,
        ef: Optional[int] = None,
        filter: Optional[List[Dict]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar vectors.
        
        Args:
            index_name: Name of the index
            query_vector: Query vector
            k: Number of results to return
            ef: Search width parameter (optional)
            filter: Filter conditions (optional)
        
        Returns:
            List of search results with 'id', 'distance', and optional 'vector'
        """
        endpoint = f"/api/v1/index/{index_name}/search"
        
        payload = {
            "vector": query_vector,
            "k": k
        }
        
        if ef is not None:
            payload["ef"] = ef
        
        if filter is not None:
            payload["filter"] = filter
        
        try:
            response = self._make_request("POST", endpoint, data=payload)
            
            # Endee returns MessagePack for search results
            content_type = response.headers.get("Content-Type", "")
            
            if "application/msgpack" in content_type:
                # Decode MessagePack response
                # Endee returns a ResultSet structure: {"results": [VectorResult, ...]}
                # Each VectorResult has: similarity, id, meta, filter, norm, vector
                data = msgpack.unpackb(response.content, raw=False)
                
                # Handle ResultSet structure
                if isinstance(data, dict) and "results" in data:
                    results = []
                    for result in data["results"]:
                        # result is a VectorResult with: similarity, id, filter, norm, vector
                        parsed_result = {
                            "id": result.get("id", ""),
                            "similarity": result.get("similarity", 0.0),
                            "distance": 1.0 - result.get("similarity", 0.0),  # Convert similarity to distance
                            "filter": result.get("filter", ""),
                            "norm": result.get("norm", 0.0)
                        }
                        # Include vector if present
                        if "vector" in result:
                            parsed_result["vector"] = result["vector"]
                        results.append(parsed_result)
                    return results
                elif isinstance(data, list):
                    # Direct list of results
                    # Endee returns: [similarity, id, meta, filter, norm, vector] for each result
                    results = []
                    for result in data:
                        if isinstance(result, list) and len(result) >= 5:
                            # Tuple/list format: [similarity, id, meta, filter, norm, vector]
                            similarity = float(result[0]) if len(result) > 0 else 0.0
                            result_id = result[1] if len(result) > 1 else ""
                            # meta = result[2] if len(result) > 2 else b''
                            filter_str = result[3] if len(result) > 3 else ""
                            norm = float(result[4]) if len(result) > 4 else 0.0
                            vector = result[5] if len(result) > 5 else []
                            
                            parsed_result = {
                                "id": result_id,
                                "similarity": similarity,
                                "distance": 1.0 - similarity,
                                "filter": filter_str,
                                "norm": norm
                            }
                            if vector:
                                parsed_result["vector"] = vector
                            results.append(parsed_result)
                        elif isinstance(result, dict):
                            # Dictionary format (fallback)
                            parsed_result = {
                                "id": result.get("id", ""),
                                "similarity": result.get("similarity", 0.0),
                                "distance": 1.0 - result.get("similarity", 0.0),
                                "filter": result.get("filter", ""),
                                "norm": result.get("norm", 0.0)
                            }
                            if "vector" in result:
                                parsed_result["vector"] = result["vector"]
                            results.append(parsed_result)
                        else:
                            # Try to access as object attributes
                            parsed_result = {
                                "id": getattr(result, "id", ""),
                                "similarity": getattr(result, "similarity", 0.0),
                                "distance": 1.0 - getattr(result, "similarity", 0.0),
                                "filter": getattr(result, "filter", ""),
                                "norm": getattr(result, "norm", 0.0)
                            }
                            if hasattr(result, "vector"):
                                parsed_result["vector"] = result.vector
                            results.append(parsed_result)
                    return results
                else:
                    # Fallback: try to extract results from unknown structure
                    return []
            else:
                # Fallback to JSON if content-type suggests it
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error searching: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_index_info(self, index_name: str) -> Optional[Dict[str, Any]]:
        """Get information about an index."""
        endpoint = f"/api/v1/index/{index_name}/info"
        
        try:
            response = self._make_request("GET", endpoint)
            return response.json()
        except Exception:
            return None
    
    def delete_index(self, index_name: str) -> bool:
        """Delete an index."""
        endpoint = f"/api/v1/index/{index_name}/delete"
        
        try:
            response = self._make_request("DELETE", endpoint)
            return response.status_code == 200
        except Exception:
            return False
