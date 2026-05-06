"""
Stealth 模块 — 隐藏浏览器自动化指纹
模仿真实浏览器环境，绕过反爬虫检测
"""

STEALTH_JS = """
// ===== 1. 隐藏 webdriver 标记 =====
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined
});

// ===== 2. 伪装插件列表 =====
Object.defineProperty(navigator, 'plugins', {
    get: () => [
        { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer' },
        { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai' },
        { name: 'Native Client', filename: 'internal-nacl-plugin' }
    ]
});

// ===== 3. 伪装语言环境 =====
Object.defineProperty(navigator, 'languages', {
    get: () => ['zh-CN', 'zh', 'en-US', 'en']
});

// ===== 4. 伪装硬件信息 =====
Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 8 });
Object.defineProperty(navigator, 'deviceMemory', { get: () => 8 });
Object.defineProperty(navigator, 'maxTouchPoints', { get: () => 0 });

// ===== 5. 伪造 Chrome 对象 =====
window.chrome = {
    runtime: { connect: () => {} },
    loadTimes: function() {},
    csi: function() {},
    app: {}
};

// ===== 6. 覆盖权限查询 =====
const originalQuery = window.navigator.permissions.query;
window.navigator.permissions.query = (parameters) => (
    parameters.name === 'notifications'
        ? Promise.resolve({ state: 'denied' })
        : originalQuery(parameters)
);

// ===== 7. WebGL 伪装 =====
const getParam = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(parameter) {
    // UNMASKED_VENDOR_WEBGL
    if (parameter === 37445) return 'Intel Inc.';
    // UNMASKED_RENDERER_WEBGL  
    if (parameter === 37446) return 'Intel Iris OpenGL Engine';
    return getParam(parameter);
};

// ===== 8. 覆盖 toString 检测 =====
const originalBind = Function.prototype.bind;
Function.prototype.bind = function() {
    const result = originalBind.apply(this, arguments);
    return result;
};

// ===== 9. 隐藏 Selenium/Playwright 痕迹 =====
if (window.navigator.userAgent.includes('Headless')) {
    Object.defineProperty(navigator, 'userAgent', {
        get: () => 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    });
}
"""


def apply_stealth(page):
    """给 Playwright 页面应用 stealth 伪装"""
    page.add_init_script(STEALTH_JS)


def apply_stealth_to_context(context):
    """给 BrowserContext 添加 stealth 参数"""
    # 已通过 add_init_script 在页面层面实现
    pass
