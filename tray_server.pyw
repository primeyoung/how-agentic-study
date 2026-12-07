# -*- coding: utf-8 -*-
"""
托盘服务控制器（放在项目根目录）
- 启动 python tools/serve.py（隐藏窗口）
- 自动打开 http://127.0.0.1:18840/zh/
- 右下角托盘图标：打开网页 / 终止服务并退出
- 任何错误都会弹窗显示具体报错（不依赖控制台）
依赖：pystray、pillow（缺失时自动尝试 pip 安装）
"""
import os
import subprocess
import sys
import time
import traceback
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "tray_server.log")
URL = "http://127.0.0.1:18840/zh/"
SERVER_CMD = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join("tools", "serve.py")]


def _fix_streams():
    """pythonw 下 stdout/stderr 是 None，任何库往里写东西都会崩溃。"""
    for name in ("stdout", "stderr"):
        if getattr(sys, name) is None:
            try:
                setattr(sys, name, open(LOG_FILE, "a", encoding="utf-8", buffering=1))
            except Exception:
                setattr(sys, name, open(os.devnull, "w"))


_fix_streams()


def log(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(time.strftime("[%Y-%m-%d %H:%M:%S] ") + str(msg) + "\n")
    except Exception:
        pass


def show_error(msg):
    """弹窗显示错误（GUI 环境，不依赖控制台）。"""
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, str(msg)[:1500], "tray_server 错误", 0x10)
    except Exception:
        pass


log("=== 启动 ===")
log("python: " + sys.executable)
log("ROOT: " + BASE_DIR)

try:
    import pystray
    from PIL import Image, ImageDraw
except Exception:
    err = traceback.format_exc()
    log(err)
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "pystray", "pillow"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        import pystray
        from PIL import Image, ImageDraw
    except Exception:
        err2 = traceback.format_exc()
        log(err2)
        show_error("导入/安装 pystray 失败：\n" + err2)
        sys.exit(1)

proc = None


def make_icon_image():
    img = Image.new("RGB", (64, 64), (30, 30, 30))
    d = ImageDraw.Draw(img)
    d.ellipse((12, 12, 52, 52), fill=(76, 175, 80))
    d.ellipse((26, 26, 38, 38), fill=(255, 255, 255))
    return img


def start_server():
    global proc
    serve_py = os.path.join(BASE_DIR, "tools", "serve.py")
    if not os.path.exists(serve_py):
        msg = "错误: 找不到 tools/serve.py\nROOT=" + BASE_DIR
        log(msg)
        show_error(msg)
        return False
    if proc is None or proc.poll() is not None:
        log("启动服务: " + " ".join(SERVER_CMD))
        proc = subprocess.Popen(
            SERVER_CMD,
            cwd=BASE_DIR,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    return True


def open_page(icon=None, item=None):
    webbrowser.open(URL)


def quit_app(icon, item):
    global proc
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    icon.stop()


def main():
    try:
        start_server()
        time.sleep(2)
        webbrowser.open(URL)
        log("浏览器已打开，进入托盘循环")
    except Exception:
        log(traceback.format_exc())

    menu = pystray.Menu(
        pystray.MenuItem("打开网页", open_page, default=True),
        pystray.MenuItem("终止服务并退出", quit_app),
    )
    icon = pystray.Icon("serve", make_icon_image(), "本地服务控制", menu)
    icon.run()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err = traceback.format_exc()
        log(err)
        show_error(err)
