# -*- coding: utf-8 -*-
"""
纯代码画圣诞树（还原抖音【萧安的作品】极光冰晶粒子圣诞树）
======================================================
包含视频左侧展示的全部核心数学函数，并内置零依赖本地预览服务。
直接运行 `python christmas_tree.py` 即可在浏览器中打开高清 3D 动态圣诞树。
"""

from __future__ import annotations

import argparse
import functools
import http.server
from math import cos, exp, pi, sin
from pathlib import Path
import socket
import socketserver
import urllib.parse
import webbrowser


# ---------------------------------------------------------------------------
# 视频中展示的 7 个核心数学造型与光效函数
# ---------------------------------------------------------------------------

def ember(speed: float, angle: float, age: float) -> tuple[float, float]:
    """底部开场横扫时向外扩散并轻微上浮的星火粒子轨迹。"""
    reach = 1 - exp(-1.6 * age)
    x = speed * cos(angle) * reach
    y = speed * sin(angle) * reach
    return x, y + 0.14 * age ** 2


def bloom(distance: float, radius: float) -> float:
    """高斯型径向柔光衰减曲线，用于星光与粒子辉光。"""
    falloff = distance / radius
    return exp(-falloff ** 2)


def starlight(angle: float, time: float) -> float:
    """树顶立体五角星的八芒衍射星芒与呼吸脉冲。"""
    pulse = 0.86 + 0.14 * cos(time)
    rays = abs(cos(4 * angle))
    return pulse * rays ** 12


def garland(height: float, time: float) -> tuple[float, float]:
    """环绕圆锥树身盘旋而上的流光丝带螺旋参数方程。"""
    turn = 10 * pi * height
    phase = turn + time * 0.25
    radius = 1 - height
    return radius * cos(phase), height


def snowflake(index: float, time: float, height: float) -> tuple[float, float]:
    """漫天飘雪粒子的水平微摆与循环下落位置。"""
    drift = sin(index + time * 0.18)
    fall = (index + time * 0.03) % 1
    return drift, height * fall


def shimmer(seed: float, time: float) -> float:
    """高次幂星尘钻石闪烁函数（高光锐利、暗部柔和）。"""
    wave = 0.5 + 0.5 * sin(seed + time)
    return 0.2 + 0.8 * wave ** 6


def ripple(angle: float, time: float) -> float:
    """冰湖地面同心椭圆星环的微幅水波扰动。"""
    return 1 + 0.02 * cos(3 * angle - time)


# ---------------------------------------------------------------------------
# 一键启动本地预览并打开浏览器
# ---------------------------------------------------------------------------

def get_lan_ip() -> str:
    """获取本机局域网 IPv4 地址，方便同一 Wi-Fi 下的苹果/安卓手机直接访问。"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def main() -> None:
    parser = argparse.ArgumentParser(description="启动纯代码极光冰晶 3D 圣诞树预览")
    parser.add_argument("--port", type=int, default=0, help="指定本地端口号（默认自动分配空闲端口）")
    parser.add_argument("--to", type=str, default="", help="定制祝福对象姓名，例如 --to 小美")
    parser.add_argument("--msg", type=str, default="", help="完全自定义底部祝福语")
    parser.add_argument("--no-open", action="store_true", help="仅启动服务，不自动弹出系统浏览器")
    args = parser.parse_args()

    web_dir = Path(__file__).resolve().parent
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(web_dir))

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", args.port), handler) as httpd:
        port = httpd.server_address[1]
        query = {}
        if args.msg:
            query["msg"] = args.msg
        elif args.to:
            query["to"] = args.to
        qs = f"?{urllib.parse.urlencode(query)}" if query else ""
        url = f"http://127.0.0.1:{port}/index.html{qs}"
        lan_ip = get_lan_ip()
        lan_url = f"http://{lan_ip}:{port}/index.html{qs}"

        print("=" * 62)
        print("🎄 纯代码极光冰晶圣诞树已启动！")
        print(f"💻 电脑浏览器访问: {url}")
        print(f"📱 苹果/安卓手机访问（连接同一Wi-Fi或热点）: {lan_url}")
        print("💡 按 Ctrl+C 可停止预览服务")
        print("=" * 62)

        if not args.no_open:
            webbrowser.open(url)

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止服务，圣诞快乐！Merry Christmas!")


if __name__ == "__main__":
    main()
