# Chrome Automator

> Browser automation Docker image with stealth anti-detection and
> REST API — human-like behavior simulation for Chinese platforms.
>
> 浏览器自动化 Docker 镜像，带反检测伪装和 REST API，
> 模拟真人行为，面向国内平台（小红书、百度等）。

---

## Quick Start (快速开始)

### Build (构建镜像)

```bash
docker build -t chrome-automator .
```

### Run (运行容器)

```bash
docker run -d --name chrome-automator \
  -p 8000:8000 \
  -p 39222:39222 \
  chrome-automator
```

### Verify (验证)

```bash
curl http://localhost:8000/health
# {"status":"ok","service":"chrome-automator"}
```

---

## API Endpoints (接口列表)

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | 健康检查 |
| GET | /version | 版本信息 |
| GET | /api | API 文档 |
| POST | /browser/start | 启动浏览器 |
| POST | /browser/stop | 停止浏览器 |
| POST | /navigate | 导航到 URL |
| POST | /screenshot | 截图 |
| POST | /extract | 提取页面文本 |
| POST | /scroll | 模拟滚动 |
| POST | /search/xiaohongshu | 小红书搜索 |
| POST | /execute | 执行 JavaScript |

### Example: Navigate (导航示例)

```bash
curl -X POST http://localhost:8000/navigate \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.baidu.com"}'
```

### Example: Screenshot (截图示例)

```bash
curl -X POST http://localhost:8000/screenshot \
  -o screenshot.png
```

---

## Architecture (架构设计)

```
┌─────────────────────────────────────────────┐
│              Container (Debian 13.4)         │
│                                              │
│  ┌──────────────┐    ┌───────────────────┐   │
│  │   Chromium    │◄───│  Flask REST API   │   │
│  │  (Headless)   │    │  (Gunicorn)       │   │
│  │  CDP:39222    │    │  Port 8000        │   │
│  └──────────────┘    └───────────────────┘   │
│         ▲                    ▲                │
│         │ Stealth JS         │ JSON           │
│         ▼                    │                │
│  ┌──────────────┐            │                │
│  │  Stealth.js  │            │                │
│  │ 9-layer 伪装  │            │                │
│  └──────────────┘            │                │
│         │                    │                │
│         ▼                    ▼                │
│  ┌──────────────────────────────────────┐    │
│  │  Human Behavior Simulation           │    │
│  │  (随机延迟 / 逐字输入 / 渐进滚动)      │    │
│  └──────────────────────────────────────┘    │
└─────────────────────────────────────────────┘
```

### Module Structure (模块结构)

```
chrome-automator/
├── Dockerfile             # 镜像构建 (Debian + Chromium + Python)
├── requirements.txt       # Python 依赖
├── run.py                 # 启动入口
├── app/
│   ├── __init__.py
│   ├── api.py             # REST API 层 (11 个端点)
│   ├── browser.py         # Playwright 浏览器管理 (本地/CDP 双模式)
│   └── stealth.py         # 反检测伪装 JS (9 层)
├── scripts/
│   └── entrypoint.sh      # 容器启动脚本
├── ssh_debug.py           # SSH 调试工具
└── ssh_expect.py          # SSH 免交互执行工具
```

### Three Core Modules (三大核心模块)

**1. api.py** — REST API Layer
Flask-based HTTP interface. 11 endpoints covering navigation,
screenshot, content extraction, scrolling, JS execution.
Entry point: `start_server(host, port, cdp_url)`.

**2. browser.py** — Playwright Browser Manager
- Dual mode: local launch or remote CDP connection
- Human behavior simulation: random delays (0.3-1.5s),
  character-by-character typing (50-200ms per key),
  natural scrolling with back-scroll
- Pages created with Chinese locale (zh-CN, Asia/Shanghai)

**3. stealth.py** — Anti-Detection Layer
9-layer JavaScript stealth injected before any page loads:

| Layer | What It Hides |
|-------|---------------|
| 1 | `navigator.webdriver` → undefined |
| 2 | Fake plugin list (PDF, Native Client) |
| 3 | Language spoof (zh-CN, en-US) |
| 4 | Hardware: 8 cores, 8GB RAM |
| 5 | Fake `window.chrome` object |
| 6 | Permission query override |
| 7 | WebGL vendor spoof (Intel) |
| 8 | Function.prototype.bind cover |
| 9 | Headless UA override |

---

## Configuration (配置)

### Environment Variables (环境变量)

| Variable | Default | Description |
|----------|---------|-------------|
| CDP_URL | (empty) | Connect to existing Chrome via CDP |
| API_HOST | 0.0.0.0 | API 监听地址 |
| API_PORT | 8000 | API 监听端口 |

### Remote CDP Mode (远程连接模式)

If you already have a Chrome running with CDP exposed:

```bash
docker run -d --name chrome-automator \
  -e CDP_URL="http://host.docker.internal:39222" \
  -p 8000:8000 \
  chrome-automator
```

---

## Anti-Bot Notes (反爬说明)

This project **cannot** solve IP-level blocking. Data-center IPs
(Alibaba Cloud, AWS, Tencent Cloud) are flagged by Chinese platforms:

| Platform | Status | Solution |
|----------|--------|----------|
| Baidu | CAPTCHA | Residential proxy needed |
| Xiaohongshu | 300012 error | Residential IP needed |
| Zhihu | 403 | Residential IP needed |

The stealth layer only hides **browser fingerprints**,
not network-level detection. For production use, pair with
a residential proxy or run on a home broadband connection.

---

## Development (开发指南)

### Local Dev (本地开发)

```bash
# Install dependencies
pip install -r requirements.txt
pip install playwright
playwright install chromium

# Run locally
python run.py

# Test
curl http://localhost:8000/health
```

### Test Flow (测试流程)

```bash
# 1. Start browser
curl -X POST http://localhost:8000/browser/start

# 2. Navigate
curl -X POST http://localhost:8000/navigate \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.baidu.com"}'

# 3. Screenshot
curl -X POST http://localhost:8000/screenshot -o test.png

# 4. Stop
curl -X POST http://localhost:8000/browser/stop
```

### TODO / Future Improvements

- [ ] Add OpenClaw-style snapshot → ref → click loop
- [ ] Add session persistence (storage_state save/load)
- [ ] Add multi-tab support
- [ ] Add rate limiting / concurrency control
- [ ] Migrate to FastAPI for async support
- [ ] Add Playwright codegen integration
- [ ] Add Docker Compose with proxy sidecar

---

## License

MIT
