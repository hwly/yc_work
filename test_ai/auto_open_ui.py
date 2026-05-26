import time
import json
import webbrowser
import socket


def server_ready(host='127.0.0.1', port=5000, timeout=5):
    s = socket.socket()
    s.settimeout(1)
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            s.connect((host, port))
            s.close()
            return True
        except OSError:
            time.sleep(0.2)
    return False


def main():
    sid, pid = '10388', '11628046'
    url = f'http://127.0.0.1:5000/?sid={sid}&pid={pid}'
    if not server_ready():
        print("Flask 服务器还没启动或端口不可用，请先启动服务器。")
        return
    webbrowser.open(url)

if __name__ == '__main__':
    main()
