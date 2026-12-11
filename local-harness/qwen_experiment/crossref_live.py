import os
import json
import time
import logging
from urllib.parse import quote
import requests

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CrossrefLocalHarness:
    def __init__(self, cache_dir):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def _get_cached_response(self, query, key):
        """从缓存加载响应"""
        cache_path = os.path.join(self.cache_dir, f"{key}.json")
        if os.path.exists(cache_path):
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def _save_response(self, query, key, response):
        """保存响应到缓存"""
        cache_path = os.path.join(self.cache_dir, f"{key}.json")
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(response, f, ensure_ascii=False, indent=2)

    def _make_request(self, query, timeout=10):
        """向 Crossref 发起请求"""
        url = "https://api.crossref.org/works"
        encoded_query = query  # No encoding needed if already encoded by requests.get's params handling
        params = {
            'query.bibliographic': encoded_query,
            'rows': 6
        }

        try:
            logger.info(f"请求: {url}?{params}")
            response = requests.get(url, params=params, timeout=timeout)
            logger.info(f"状态码: {response.status_code}")
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"请求失败: {response.status_code} {response.text[:200]}")
                return {'error': f"HTTP {response.status_code}", 'raw': response.text[:200]}
        except Exception as e:
            logger.error(f"请求异常: {str(e)}")
            return {'error': str(e), 'raw': str(e)}

    def _extract_basic_info(self, item):
        """提取论文基本信息"""
        try:
            title = item.get('title', [''])[0] if isinstance(item.get('title'), list) else item.get('title', '')
            doi = item.get('DOI', '')
            year = item.get('created', {}).get('date-parts', [[None]])[-1][0] if item.get('created') else None
            return {
                'title': title,
                'doi': doi,
                'year': year
            }
        except Exception as e:
            logger.error(f"提取信息失败: {str(e)}")
            return {}

    def _process_response(self, response):
        """处理响应，提取有效条目"""
        results = []
        if 'message' in response and response['message'].get('items'):
            items = response['message']['items']
            for i, item in enumerate(items[:6]):  # 限制前六条
                basic_info = self._extract_basic_info(item)
                if basic_info.get('title') and basic_info.get('doi'):
                    results.append(basic_info)
        return results

    def search(self, query, out_dir):
        """主搜索函数，使用公开 Crossref API"""
        key = f"{query}_{int(time.time())}"
        cached = self._get_cached_response(query, key)

        if cached and 'error' not in cached:
            logger.info(f"缓存命中: {key}")
            return cached

        try:
            response = self._make_request(query)
            if 'error' in response:
                # 如果失败，记录错误但不返回空结果
                error_log_path = os.path.join(out_dir, f"{key}_error.log")
                with open(error_log_path, 'w', encoding='utf-8') as f:
                    f.write(json.dumps(response, ensure_ascii=False, indent=2))
                logger.error(f"错误记录写入: {error_log_path}")
                return {'error': response['error'], 'raw': response.get('raw', '')}

            # 提取有效数据
            results = self._process_response(response)
            if not results:
                logger.info("未找到匹配条目")
                return {'error': "未找到匹配条目", 'raw': response.get('raw', '')}

            # 记录原始响应
            self._save_response(query, key, response)

            # 仅返回基础信息
            return {
                'results': results,
                'status': 'success',
                'timestamp': time.time(),
                'url': f"https://api.crossref.org/works?query.bibliographic={quote(query, safe='')}&rows=6"
            }

        except Exception as e:
            logger.error(f"处理失败: {str(e)}")
            return {'error': str(e), 'raw': str(e)}


def register(r):
    """注册工具到 r """
    r.add_tool("crossref_search", CrossrefLocalHarness, "使用 Crossref API 检索学术论文")
    return r


def handle(query, out_dir, r=None):
    """处理函数入口"""
    if not r:
        raise ValueError("注册的 r 实例缺失")

    harness = r.tools.get("crossref_search")
    if not harness:
        raise ValueError("未找到 crossref_search 工具")

    # 创建目录结构以存储结果
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # 执行搜索
    result = harness.search(query, out_dir)
    return result


# 完整示例使用方式：
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="使用 Crossref API 检索学术论文")
    parser.add_argument("--query", required=True, help="搜索关键词")
    parser.add_argument("--out_dir", required=True, help="输出缓存目录")
    args = parser.parse_args()

    # 初始化并注册工具
    r = type('Registry', (), {})()
    register(r)

    # 执行搜索
    result = handle(args.query, args.out_dir, r)

    # 打印结果
    if 'error' in result:
        print(f"搜索失败: {result['error']}")
    else:
        print("搜索成功:")
        for i, item in enumerate(result['results'][:3], 1):  # 只打印前3条
            print(f"{i}. {item['title']} (DOI: {item['doi']}, {item['year']})")
        print(f"完整结果: {len(result['results'])} 条")
