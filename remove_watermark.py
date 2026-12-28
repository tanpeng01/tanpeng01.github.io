#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
去水印 / 去平台壳脚本

用法：
    python remove_watermark.py 输入.html [输出.html]
    不写输出文件时，默认生成 输入_clean.html

会做四件事：
1. 去掉平台注入的壳脚本（ZCode 的 /.__zcode/zcode-site.js、豆包妙搭的宿主 bootstrap）
2. 去掉编辑器属性 data-inspector-id
3. 去掉页面里的 "T · P" 签名水印（元素 + 对应 CSS）
4. 去掉芝麻/字节系分析脚本与其它残留的平台 script

只改这几处，页面本身的 HTML/CSS/JS 不动。
"""
import re
import sys
from pathlib import Path

PLATFORM_SCRIPT_MARKERS = ("__zcode", "zcode-site.js", "lf3-", "lf1-", "slardar")


def remove_platform_shell(html: str) -> str:
    def _drop_script(m):
        tag = m.group(0)
        return "" if any(k in tag for k in PLATFORM_SCRIPT_MARKERS) else tag

    html = re.sub(r"<script\b[^>]*>\s*</script>", _drop_script, html, flags=re.I)

    m = re.search(r'<meta\s+charset="utf-8"', html)
    if m and m.start() > 2000:
        html = '<!DOCTYPE html>\n<html lang="en">\n<head>\n' + html[m.start():]

    html = re.sub(r'\s*data-inspector-id="[^"]*"', "", html)
    return html


def remove_tp_watermark(html: str) -> str:
    html = re.sub(r'<div[^>]*\bclass="brand-tp"[^>]*>.*?</div>\s*', "", html, flags=re.S)
    html = re.sub(r"\.brand-tp\s*\{[^}]*\}", "", html)
    return html


def clean(html: str) -> str:
    html = remove_platform_shell(html)
    html = remove_tp_watermark(html)
    return html


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(src.stem + "_clean.html")

    raw = src.read_text(encoding="utf-8")
    cleaned = clean(raw)

    removed = len(raw) - len(cleaned)
    out.write_text(cleaned, encoding="utf-8", newline="\n")
    print(f"输入 {src} ({len(raw)} 字符)")
    print(f"输出 {out} ({len(cleaned)} 字符)")
    print(f"共移除 {removed} 字符")


if __name__ == "__main__":
    main()
