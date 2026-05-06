"""
Chrome Automator REST API
提供浏览器自动化能力的 HTTP 接口
"""

import json
import time
import re
from flask import Flask, request, jsonify
from .browser import (
    get_browser, create_context, get_page, close,
    human_delay, human_scroll, human_type
)

app = Flask(__name__)

# Chrome CDP 地址（如果是远程连接模式）
CDP_URL = None


@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({'status': 'ok', 'service': 'chrome-automator'})


@app.route('/version', methods=['GET'])
def version():
    """版本信息"""
    return jsonify({
        'version': '1.0.0',
        'name': 'Chrome Automator',
        'description': '浏览器自动化 REST API，支持 stealth 伪装和真人行为模拟'
    })


@app.route('/browser/start', methods=['POST'])
def browser_start():
    """启动浏览器"""
    global CDP_URL
    data = request.get_json() or {}
    cdp = data.get('cdp_url') or CDP_URL
    headless = data.get('headless', True)

    try:
        browser = get_browser(cdp_url=cdp, headless=headless)
        create_context(browser)
        return jsonify({'success': True, 'message': '浏览器已启动'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/browser/stop', methods=['POST'])
def browser_stop():
    """停止浏览器"""
    close()
    return jsonify({'success': True, 'message': '浏览器已关闭'})


@app.route('/navigate', methods=['POST'])
def navigate():
    """导航到指定 URL"""
    data = request.get_json() or {}
    url = data.get('url', '')
    wait_until = data.get('wait_until', 'networkidle')
    timeout = data.get('timeout', 15000)

    if not url:
        return jsonify({'success': False, 'error': 'url 参数必填'}), 400

    try:
        page = get_page()
        page.goto(url, wait_until=wait_until, timeout=timeout)
        human_delay(1, 2)
        return jsonify({
            'success': True,
            'title': page.title(),
            'url': page.url
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/screenshot', methods=['POST'])
def screenshot():
    """截图页面"""
    try:
        page = get_page()
        output_path = '/tmp/automator_screenshot.png'
        page.screenshot(path=output_path, full_page=True)
        return jsonify({
            'success': True,
            'screenshot_path': output_path
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/extract', methods=['POST'])
def extract():
    """提取页面文本"""
    data = request.get_json() or {}
    max_chars = data.get('max_chars', 5000)

    try:
        page = get_page()
        text = page.evaluate('() => document.body.innerText')
        return jsonify({
            'success': True,
            'text': text[:max_chars],
            'title': page.title(),
            'url': page.url
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/scroll', methods=['POST'])
def scroll():
    """模拟滚动"""
    data = request.get_json() or {}
    times = data.get('times', 3)

    try:
        page = get_page()
        human_scroll(page, times)
        return jsonify({'success': True, 'message': f'已滚动 {times} 次'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/search/xiaohongshu', methods=['POST'])
def search_xiaohongshu():
    """小红书搜索"""
    data = request.get_json() or {}
    keyword = data.get('keyword', '')

    if not keyword:
        return jsonify({'success': False, 'error': 'keyword 参数必填'}), 400

    try:
        page = get_page()

        # 先打开首页
        page.goto('https://www.xiaohongshu.com', wait_until='networkidle', timeout=15000)
        human_delay(1, 2)

        # 模拟浏览（像真人一样先看看）
        human_scroll(page, 2)

        # 搜索
        page.goto(
            f'https://www.xiaohongshu.com/search_result?keyword={keyword}',
            wait_until='networkidle',
            timeout=15000
        )
        human_delay(1, 2)

        # 滚动查看结果
        human_scroll(page, 3)

        # 提取内容
        text = page.evaluate('() => document.body.innerText')
        title = page.title()

        return jsonify({
            'success': True,
            'title': title,
            'keyword': keyword,
            'content': text[:8000],
            'url': page.url
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'note': '小红书可能反爬拦截，请检查网络和IP'}), 500


@app.route('/execute', methods=['POST'])
def execute_js():
    """执行 JavaScript"""
    data = request.get_json() or {}
    script = data.get('script', '')

    if not script:
        return jsonify({'success': False, 'error': 'script 参数必填'}), 400

    try:
        page = get_page()
        result = page.evaluate(script)
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api', methods=['GET'])
def api_docs():
    """API 文档"""
    return jsonify({
        'endpoints': {
            'GET /health': '健康检查',
            'GET /version': '版本信息',
            'POST /browser/start': '启动浏览器',
            'POST /browser/stop': '停止浏览器',
            'POST /navigate': '导航到URL',
            'POST /screenshot': '截图',
            'POST /extract': '提取页面文本',
            'POST /scroll': '模拟滚动',
            'POST /search/xiaohongshu': '小红书搜索',
            'POST /execute': '执行JavaScript',
            'GET /api': 'API文档'
        }
    })


def start_server(host='0.0.0.0', port=8000, cdp_url=None):
    """启动 API 服务器"""
    global CDP_URL
    CDP_URL = cdp_url
    app.run(host=host, port=port, debug=False)
