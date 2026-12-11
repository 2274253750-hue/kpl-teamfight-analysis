import json
import hashlib
import os
import requests
from typing import Dict, Any, Optional

def register(r):
    def search_works(query: str, limit: int = 5, sort: str = "relevance", **kwargs) -> Dict[str, Any]:
        # Generate filename using hash of query
        query_hash = hashlib.md5(query.encode()).hexdigest()
        filename = f"{query_hash}.json"
        filepath = os.path.join("qwen_experiment", "literature", "crossref", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Prepare parameters for Crossref API
        params = {
            'query': query,
            'sort': sort,
            'limit': limit,
            'rows': limit,
            'filter': 'has_fulltext:true',
        }
        params.update(kwargs)

        try:
            response = requests.get('https://api.crossref.org/works', params=params)
            # Store original JSON and status
            data = {
                'url': response.url,
                'status': response.status_code,
                'json': response.json()
            }
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            # Return compact string with first 5 titles and DOIs
            results = data['json'].get('message', {}).get('items', [])
            compact_str = ""
            for i, item in enumerate(results[:limit]):
                title = item.get('title', [''])[0] if item.get('title') else "No Title"
                doi = item.get('DOI', 'No DOI')
                compact_str += f"{i+1}. {title} (DOI: {doi})\n"
            return {
                'compact_result': compact_str.strip(),
                'filename': filename,
                'original_data': data
            }
        except Exception as e:
            return {'compact_result': f"Error: {str(e)}", 'filename': filename, 'original_data': None}

    r.add_tool("search_works", "Search scholarly works via Crossref API, returns first 5 titles and DOIs.", 
               {
                   "type": "object",
                   "properties": {
                       "query": {"type": "string", "description": "Search query string"},
                       "limit": {"type": "integer", "default": 5, "description": "Number of results to return"},
                       "sort": {"type": "string", "default": "relevance", "description": "Sort parameter (e.g., 'relevance', 'date')"},
                       "filter": {"type": "string", "default": "has_fulltext:true", "description": "Optional filter, e.g., 'has_fulltext:true'"}
                   },
                   "required": ["query"]
               }, search_works)
