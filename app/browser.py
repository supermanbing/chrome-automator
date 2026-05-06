"""
Browser 模块 — Playwright 浏览器管理
支持本地启动和远程 CDP 连接两种模式
"""

import time
import random
from typing import Optional
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from .stealth import apply_stealth

# 全局浏览器实例
_playwright = None
_browser: Optional[Browser] = None
_context: Optional[BrowserContext] = None
_page: Optional[Page] = None


def get_browser(cdp_url: str = None, headless: bool = True) -> Browser:
    """获取浏览器实例"""
    global _playwright, _browser

    if _browser and _browser.is_connected():
        return _browser

    _playwright = sync_playwright().start()

    if cdp_url:
        # 连接到已有的 Chrome（远程 CDP）
        _browser = _playwright.chromium.connect_over_cdp(cdp_url)
    else:
        # 本地启动 Chrome
        _browser = _playwright.chromium.launch(
            headless=headless,
            args=[
                '--no-sandbox',
                '--disable-gpu',
                '--disable-software-rasterizer',
                '--disable-dev-shm-usage',
                '--no-first-run',
                '--no-default-browser-check',
                '--disable-blink-features=AutomationControlled',
            ]
        )
    return _browser


def create_context(browser: Browser = None) -> BrowserContext:
    """创建带伪装的新页面上下文"""
    global _context
    b = browser or _browser
    if not b:
        raise RuntimeError("浏览器未启动，请先调用 get_browser()")

    _context = b.new_context(
        viewport={'width': 1280, 'height': 900},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        locale='zh-CN',
        timezone_id='Asia/Shanghai',
        device_scale_factor=1,
        has_touch=False,
        is_mobile=False,
    )

    # 创建页面并应用 stealth
    page = _context.new_page()
    apply_stealth(page)
    return _context


def get_page() -> Page:
    """获取当前页面"""
    global _page
    if not _page or _page.is_closed():
        ctx = create_context()
        _page = ctx.pages[0] if ctx.pages else ctx.new_page()
    return _page


def human_delay(min_sec: float = 0.3, max_sec: float = 1.5):
    """人类风格的随机延迟"""
    time.sleep(random.uniform(min_sec, max_sec))


def human_scroll(page: Page, times: int = 3):
    """模拟人类逐渐向下滚动"""
    for i in range(times):
        distance = random.randint(200, 500)
        page.evaluate(f'window.scrollBy(0, {distance})')
        human_delay(0.5, 1.2)
    # 偶尔往回滚一点（人类行为）
    if random.random() < 0.3:
        page.evaluate(f'window.scrollBy(0, -{random.randint(50, 150)})')
        human_delay(0.2, 0.5)


def human_type(page: Page, text: str, selector: str = None):
    """模拟人类逐字输入"""
    if selector:
        page.fill(selector, '')
        page.click(selector)
        human_delay(0.2, 0.5)
    for char in text:
        if selector:
            page.type(selector, char, delay=random.randint(50, 200))
        else:
            page.keyboard.type(char, delay=random.randint(50, 200))
        time.sleep(random.uniform(0.02, 0.1))


def close():
    """关闭浏览器"""
    global _playwright, _browser, _context, _page
    try:
        if _context:
            _context.close()
        if _browser:
            _browser.close()
        if _playwright:
            _playwright.stop()
    except:
        pass
    _playwright = None
    _browser = None
    _context = None
    _page = None
