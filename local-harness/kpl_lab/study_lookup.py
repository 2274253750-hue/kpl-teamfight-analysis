import requests
import json
import os
import time
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse

def find_studies(query: str, out_dir: str, per_page: int = 5) -> List[Dict[str, Any]]:
    """
    使用OpenAlex官方works API检索研究题名、DOI、年份和原文链接。
    仅使用公开请求，无凭据，15秒超时。
    保存真实HTTP状态、URL、原始JSON到指定目录，返回结果。
    """
    base_url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per_page": per_page,
        "filter": "is_oa:true"
    }
    headers = {
        "Accept": "application/json",
        "User-Agent": "ResearchHUD/1.0"
    }

    results = []
    base_out_dir = out_dir
    os.makedirs(base_out_dir, exist_ok=True)

    # 遍历分页
    page = 1
    while page == 1:
        params['page'] = page
        url = base_url + '?' + '&'.join([f'{k}={v}' for k, v in params.items()])
        
        try:
            response = requests.get(url, headers=headers, timeout=15)
            status_code = response.status_code
            raw_json = response.json()
            
            # 保存原始JSON和元数据
            filename = f"page_{page}.json"
            filepath = os.path.join(base_out_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    "status_code": status_code,
                    "url": url,
                    "raw_json": raw_json
                }, f, indent=2, ensure_ascii=False)
            
            # 提取数据
            works = raw_json.get('results', [])
            if not works:
                break  # 无更多结果
            
            for work in works:
                title = work.get('title', 'Untitled')
                doi = work.get('doi', 'No DOI')
                year = work.get('publication_year')
                url = work.get('url')
                # 如果没有url，尝试从doi构建
                if not url and doi is not None and doi.startswith('10.'):
                    # 简化处理，实际中可能需要更复杂的DOI解析
                    url = f"https://doi.org/{doi}"
                
                # 原始记录包含完整信息
                result = {
                    "title": title,
                    "doi": doi,
                    "year": year,
                    "url": url,
                    "source_url": url,
                    "raw_data": raw_json
                }
                results.append(result)

            page += 1
            
        except requests.exceptions.Timeout:
            print("请求超时，终止检索。")
            break
        except requests.exceptions.RequestException as e:
            print(f"HTTP请求失败: {e}")
            break
        except json.JSONDecodeError:
            print("响应非JSON格式，跳过。")
            break

    return results
