# utils/crawler.py
import requests
import json
import hashlib
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import time


# 自定义异常类
class NoGameFound(Exception): pass


class DownloadNotFound(Exception): pass


class APIError(Exception): pass


class TouchGalCrawler:
    """TouchGal API 爬虫 - 同步版本"""

    def __init__(self, cache_dir: str = "/tmp/touchgal_cache", enable_nsfw: bool = False):
        self.base_url = "https://www.touchgal.us/api"
        self.search_url = f"{self.base_url}/search"
        self.download_url = f"{self.base_url}/patch/resource"
        self.cache_dir = cache_dir
        self.enable_nsfw = enable_nsfw

        # 创建缓存目录
        os.makedirs(cache_dir, exist_ok=True)
        os.makedirs(os.path.join(cache_dir, "images"), exist_ok=True)

    def search_game(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """搜索游戏信息"""
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        # 构造查询参数
        query_string = json.dumps([{"type": "keyword", "name": keyword}])

        payload = {
            "queryString": query_string,
            "limit": limit,
            "searchOption": {
                "searchInIntroduction": True,
                "searchInAlias": True,
                "searchInTag": True
            },
            "page": 1,
            "selectedType": "all",
            "selectedLanguage": "all",
            "selectedPlatform": "all",
            "sortField": "resource_update_time",
            "sortOrder": "desc",
            "selectedYears": ["all"],
            "selectedMonths": ["all"]
        }

        cookies = {
            "kun-patch-setting-store|state|data|kunNsfwEnable": "all" if self.enable_nsfw else "sfw"
        }

        try:
            response = requests.post(
                self.search_url,
                json=payload,
                headers=headers,
                cookies=cookies,
                timeout=15
            )

            if response.status_code != 200:
                raise APIError(f"API请求失败: {response.status_code} - {response.text}")

            data = response.json()

            if not isinstance(data, dict) or "galgames" not in data:
                raise APIError("API返回了无效的数据结构")

            if not data.get("galgames"):
                raise NoGameFound(f"未找到游戏: {keyword}")

            games = data["galgames"]

            # 处理游戏数据，确保所有字段都存在
            for game in games:
                game.setdefault('platform', [])
                game.setdefault('language', [])
                game.setdefault('banner', '')
                game.setdefault('description', '')
                game.setdefault('release_date', '')
                game.setdefault('developer', '')
                game.setdefault('publisher', '')

            return games

        except requests.RequestException as e:
            raise APIError(f"网络请求错误: {str(e)}")

    def get_downloads(self, patch_id: int) -> List[Dict[str, Any]]:
        """获取游戏下载资源"""
        params = {"patchId": patch_id}
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        try:
            response = requests.get(
                self.download_url,
                params=params,
                headers=headers,
                timeout=10
            )

            if response.status_code != 200:
                raise APIError(f"API请求失败: {response.status_code} - {response.text}")

            data = response.json()

            if not isinstance(data, list):
                raise APIError("API返回了无效的数据结构")

            if not data:
                raise DownloadNotFound(f"未找到ID为{patch_id}的下载资源")

            # 处理资源数据
            for resource in data:
                resource.setdefault('platform', [])
                resource.setdefault('size', '未知')
                resource.setdefault('code', '无')
                resource.setdefault('password', '无')
                resource.setdefault('language', [])
                resource.setdefault('note', '无')

            return data

        except requests.RequestException as e:
            raise APIError(f"网络请求错误: {str(e)}")

    def download_image(self, url: str) -> Optional[str]:
        """下载图片到本地"""
        if not url:
            return None

        filename = hashlib.md5(url.encode()).hexdigest() + ".jpg"
        filepath = os.path.join(self.cache_dir, "images", filename)

        try:
            response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })

            if response.status_code != 200:
                return None

            with open(filepath, 'wb') as f:
                f.write(response.content)

            return filepath

        except Exception:
            return None