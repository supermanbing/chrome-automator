#!/bin/bash
set -e

echo "========================================"
echo "  Chrome Automator 启动中..."
echo "========================================"

# 启动 Chromium（后台）
echo "[1/3] 启动 Chromium (headless, CDP 端口 39222)..."
chromium --headless --no-sandbox --disable-gpu \
    --disable-software-rasterizer --disable-dev-shm-usage \
    --no-first-run --no-default-browser-check \
    --disable-blink-features=AutomationControlled \
    --remote-debugging-address=0.0.0.0 \
    --remote-debugging-port=39222 \
    --user-data-dir=/home/chrome/chrome-data &
CHROME_PID=$!
echo "  Chromium PID: $CHROME_PID"

# 等待 Chromium 就绪
echo "[1/3] 等待 Chromium 就绪..."
for i in $(seq 1 15); do
    if curl -s http://127.0.0.1:39222/json/version > /dev/null 2>&1; then
        echo "  Chromium 就绪! (耗时 ${i}s)"
        break
    fi
    if [ "$i" -eq 15 ]; then
        echo "  ⚠️ Chromium 启动超时，继续尝试启动 API..."
    fi
    sleep 1
done

# 启动 Flask API
echo "[2/3] 启动 API 服务 (端口 8000)..."
cd /app
python3 -m gunicorn -w 1 -b 0.0.0.0:8000 --timeout 120 \
    'app.api:start_server(cdp_url="http://127.0.0.1:39222")' &
API_PID=$!
echo "  API PID: $API_PID"

# 等待 API 就绪
sleep 2
echo "[3/3] 服务状态检查..."
if curl -s http://127.0.0.1:8000/health > /dev/null 2>&1; then
    echo "  ✅ API 服务就绪! http://0.0.0.0:8000"
else
    echo "  ⚠️ API 服务可能未就绪，检查日志..."
fi

echo ""
echo "========================================"
echo "  ✅ 所有服务已启动!"
echo "  CDP:   ws://127.0.0.1:39222"
echo "  API:   http://127.0.0.1:8000"
echo "  Docs:  http://127.0.0.1:8000/api"
echo "========================================"

# 保持容器运行
wait $CHROME_PID
