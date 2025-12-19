# functions/api.py
import json
import os
import sys
from datetime import datetime

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from utils.crawler import TouchGalCrawler, NoGameFound, DownloadNotFound, APIError
except ImportError:
    # 如果在 Netlify 环境中导入失败，尝试直接导入
    import sys
    import os

    # 添加当前目录到路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    if parent_dir not in sys.path:
        sys.path.append(parent_dir)

    # 尝试相对导入
    try:
        from utils.crawler import TouchGalCrawler, NoGameFound, DownloadNotFound, APIError
    except ImportError:
        # 如果还失败，创建一个简单的 crawler 类
        class NoGameFound(Exception):
            pass


        class DownloadNotFound(Exception):
            pass


        class APIError(Exception):
            pass


        class TouchGalCrawler:
            def __init__(self, **kwargs):
                pass

            def search_game(self, keyword, limit=15):
                return []

            def get_downloads(self, patch_id):
                return []


def handler(event, context):
    """Netlify Function 处理函数 - 简化版本"""
    try:
        # 获取请求路径和方法
        path = event.get('path', '/')
        http_method = event.get('httpMethod', 'GET')

        # 解析查询参数
        query_params = event.get('queryStringParameters', {}) or {}

        # 解析请求体（如果是 POST）
        body = {}
        if event.get('body'):
            try:
                body = json.loads(event.get('body', '{}'))
            except:
                pass

        # 合并参数（优先使用查询参数）
        params = {**body, **query_params}

        # 路由处理
        if path.startswith('/api/search'):
            return handle_search(params)
        elif path.startswith('/api/download'):
            return handle_download(params)
        elif path == '/api/info' or path == '/.netlify/functions/api':
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'service': 'TouchGal API',
                    'version': '1.0.0',
                    'endpoints': ['/api/search', '/api/download'],
                    'timestamp': datetime.now().isoformat()
                })
            }
        else:
            # 对于其他路径，返回前端页面
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'text/html',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': """
                <!DOCTYPE html>
                <html>
                <head>
                    <title>TouchGal API</title>
                </head>
                <body>
                    <h1>TouchGal API 服务运行中</h1>
                    <p>使用 /api/search?keyword=游戏名 进行搜索</p>
                </body>
                </html>
                """
            }

    except Exception as e:
        import traceback
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'traceback': traceback.format_exc()
            })
        }


def handle_search(params):
    """处理搜索请求"""
    try:
        keyword = params.get('keyword', '').strip()
        if not keyword:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'success': False,
                    'error': '请输入搜索关键词'
                })
            }

        limit = int(params.get('limit', 15))
        nsfw = params.get('nsfw', '').lower() == 'true'

        crawler = TouchGalCrawler(enable_nsfw=nsfw)
        games = crawler.search_game(keyword, limit)

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': True,
                'count': len(games),
                'results': games
            }, ensure_ascii=False)
        }

    except NoGameFound as e:
        return {
            'statusCode': 404,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'error': str(e)
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'error': f'搜索失败: {str(e)}'
            })
        }


def handle_download(params):
    """处理下载信息请求"""
    try:
        patch_id = params.get('id', '').strip()
        if not patch_id or not patch_id.isdigit():
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'success': False,
                    'error': '无效的游戏ID'
                })
            }

        crawler = TouchGalCrawler()
        downloads = crawler.get_downloads(int(patch_id))

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': True,
                'count': len(downloads),
                'results': downloads
            }, ensure_ascii=False)
        }

    except DownloadNotFound as e:
        return {
            'statusCode': 404,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'error': str(e)
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'error': f'获取下载信息失败: {str(e)}'
            })
        }