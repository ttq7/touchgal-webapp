# netlify/functions/api.py
import json
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from utils.crawler import TouchGalCrawler, NoGameFound, DownloadNotFound, APIError
from datetime import datetime


def handler(event, context):
    """Netlify Function 处理函数"""
    try:
        http_method = event.get('httpMethod', 'GET')
        path = event.get('path', '')
        query_params = event.get('queryStringParameters', {}) or {}

        # 解析可能的 JSON body（对于 POST 请求）
        body = {}
        if event.get('body'):
            try:
                body = json.loads(event.get('body', '{}'))
            except:
                body = {}

        # 路由处理
        if path == '/api/search' and http_method == 'GET':
            return handle_search(query_params)
        elif path == '/api/search' and http_method == 'POST':
            return handle_search(body)
        elif path == '/api/download' and http_method == 'GET':
            return handle_download(query_params)
        elif path == '/api/info':
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type'
                },
                'body': json.dumps({
                    'service': 'TouchGal API Proxy',
                    'version': '1.0.0',
                    'status': 'running',
                    'timestamp': datetime.now().isoformat()
                })
            }
        elif path == '/':
            # 返回前端页面
            with open('static/index.html', 'r', encoding='utf-8') as f:
                html_content = f.read()
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'text/html',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': html_content
            }
        else:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'Not found', 'path': path})
            }

    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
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
                'body': json.dumps({'error': '请输入搜索关键词'})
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
            'body': json.dumps({'error': str(e), 'success': False})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e), 'success': False})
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
                'body': json.dumps({'error': '无效的游戏ID'})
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
            'body': json.dumps({'error': str(e), 'success': False})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e), 'success': False})
        }