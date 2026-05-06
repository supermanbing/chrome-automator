# ============================================
# Chrome Automator — 浏览器自动化容器
# ============================================
FROM debian:13.4

LABEL maintainer="supermanbing"
LABEL description="Chrome Automator - 带 Stealth 伪装的浏览器自动化 REST API"
LABEL version="1.0.0"

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# ===== 使用阿里云镜像源安装系统依赖 =====
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources \
    && sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources 2>/dev/null; \
    apt-get update && apt-get install -y --no-install-recommends \
    # Chromium 浏览器
    chromium \
    chromium-sandbox \
    # 中文字体
    fonts-noto-cjk \
    fonts-wqy-zenhei \
    # Python
    python3 \
    python3-pip \
    python3-venv \
    # 工具
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# ===== 安装 Playwright 浏览器驱动 =====
RUN python3 -m pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ \
    playwright \
    && python3 -m playwright install chromium \
    && rm -rf /root/.cache/pip

# ===== 安装 Python 依赖 =====
COPY requirements.txt /tmp/
RUN python3 -m pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ -r /tmp/requirements.txt \
    && rm -rf /root/.cache/pip

# ===== 创建 Chrome 用户 =====
RUN useradd -m -u 1001 chrome && \
    mkdir -p /home/chrome/chrome-data /app /tmp/automator && \
    chown -R chrome:chrome /home/chrome /app

# ===== 复制应用代码 =====
COPY app/ /app/app/
COPY run.py /app/
COPY scripts/entrypoint.sh /

# ===== 赋予执行权限 =====
RUN chmod +x /entrypoint.sh && \
    chown -R chrome:chrome /app

# ===== 暴露端口 =====
EXPOSE 39222 8000

# ===== 切换用户 =====
USER chrome
WORKDIR /app

# ===== 启动 =====
ENTRYPOINT ["/entrypoint.sh"]
