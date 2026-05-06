#!/usr/bin/env python3
"""Chrome Automator 启动入口"""

import sys
sys.path.insert(0, '/app')

from app.api import start_server

if __name__ == '__main__':
    # 默认 CDP 地址，可通过环境变量覆盖
    cdp_url = 'http://127.0.0.1:39222'
    import os
    if os.environ.get('CDP_URL'):
        cdp_url = os.environ['CDP_URL']

    host = os.environ.get('API_HOST', '0.0.0.0')
    port = int(os.environ.get('API_PORT', '8000'))

    start_server(host=host, port=port, cdp_url=cdp_url)
