import requests
import json
import os
import time
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode

def register(r):
    r.register_plugin(
        name="find_replay",
        description="Bilibili公开视频检索插件，用于经济缺读时的同场替代机位检索",
        input_schema={
            "keyword": "str",
            "out_dir": "str"
        },
        output_schema={
            "candidates": "List[Dict]",
            "status_code": "int",
            "final_url": "str",
            "request_body": "str",
            "error": "str"
        }
    )

def find_replay(keyword: str, out_dir: str) -> Dict[str, Any]:
    """
    Bilibili公开视频检索插件，用于经济缺读时的同场替代机位检索。
    不登录、不使用cookie，仅调用官方API。
    一旦限流则停止，非200状态报错不编结果。
    """
    # 构造请求参数
    params = {
        'search_type': 'video',
        'keyword': keyword,
        'page': 1,
        'order': 'hot',
        'duration': '',
        'from_sug': '0',
        'need_rmt': '0',
        'q_from': 'null'
    }
    
    # 构造URL
    url = "https://api.bilibili.com/x/web-interface/search/type"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive"
    }
    
    # 准备请求并保存记录
    request_body = urlencode(params)
    cache_path = os.path.join(out_dir, f"bilibili_search_{keyword.replace('/', '_').replace(' ', '_')}.json")
    request_log = {
        "url": url,
        "params": params,
        "headers": headers,
        "method": "GET",
        "timestamp": time.time()
    }
    
    try:
        # 发送请求
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        # 保存请求日志
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump({
                "http_status": response.status_code,
                "final_url": response.url,
                "request_body": request_body,
                "request_headers": headers,
                "request_params": params,
                "response_body": response.text
            }, f, ensure_ascii=False, indent=2)
        
        # 非200报错
        if response.status_code != 200:
            return {
                "candidates": [],
                "status_code": response.status_code,
                "final_url": response.url,
                "request_body": request_body,
                "error": f"HTTP状态码非200: {response.status_code}，响应内容: {response.text[:500]}"
            }
        
        # 解析响应JSON
        data = response.json()
        
        # 校验响应结构
        if 'data' not in data or 'list' not in data['data']:
            return {
                "candidates": [],
                "status_code": response.status_code,
                "final_url": response.url,
                "request_body": request_body,
                "error": "响应结构异常，缺少'data.list'字段"
            }
        
        candidates = []
        for item in data['data']['list']:
            candidate = {
                "title": item.get('title', '无标题'),
                "bvid": item.get('bvid', ''),
                "author": item.get('author', ''),
                "author_url": f"https://space.bilibili.com/{item.get('mid', '')}" if item.get('mid') else "",
                "publish_time": item.get('pub_time', ''),
                "description": item.get('desc', ''),
                "duration": item.get('duration', ''),
                "view_count": item.get('view', 0),
                "comment_count": item.get('cid', '') or item.get('comment_count', 0),
                "source": "bilibili",
                "is_verified": False,  # 标注：线索不等于同局已核验
                "score": 0  # 可扩展评分机制
            }
            candidates.append(candidate)
        
        return {
            "candidates": candidates,
            "status_code": response.status_code,
            "final_url": response.url,
            "request_body": request_body,
            "error": ""
        }
        
    except requests.exceptions.Timeout:
        return {
            "candidates": [],
            "status_code": -1,
            "final_url": url,
            "request_body": request_body,
            "error": "请求超时"
        }
    except requests.exceptions.RequestException as e:
        return {
            "candidates": [],
            "status_code": -1,
            "final_url": url,
            "request_body": request_body,
            "error": f"网络异常: {str(e)}"
        }
    except Exception as e:
        return {
            "candidates": [],
            "status_code": -1,
            "final_url": url,
            "request_body": request_body,
            "error": f"未知异常: {str(e)}"
        }
