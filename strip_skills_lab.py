#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从豆包网页托管抓下来的页面里剥掉平台壳，还原成干净的原始 HTML。

做法：托管页会在 <head> 开头注入一堆 bootstrap/水印脚本，并给每个标签加
data-inspector-id。找到原页面的 <meta charset="utf-8">，从那里截到 </html>，
去掉 data-inspector-id，再补回原样的 <!doctype html>/<html lang="zh-CN"><head>。

用法：python3 strip_skills_lab.py raw.html out/index.html
"""
import re
import sys
from pathlib import Path

PREFIX = '<!doctype html>\n<html lang="zh-CN">\n<head>\n'


def strip_shell(html: str) -> str:
    start = html.find('<meta charset="utf-8"')
    end = html.rfind('</html>')
    if start < 0 or end < 0 or end < start:
        raise SystemExit('未找到原始页面边界，页面结构可能已变化')
    core = html[start:end + len('</html>')]
    tail = html[end + len('</html>'):]
    core = re.sub(r'\s*data-inspector-id="[^"]*"', '', core)
    return PREFIX + core + ('\n' if tail.startswith('\n') else '')


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    html = src.read_text(encoding='utf-8')
    clean = strip_shell(html)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(clean, encoding='utf-8')
    print(f'{src} ({len(html)}) -> {dst} ({len(clean)})')
    bad = [k for k in ('MIAODA_APP_SETTINGS', 'ccm-header', 'data-inspector-id', 'slardar') if k in clean]
    print('residual shell markers:', bad or 'none')


if __name__ == '__main__':
    main()
