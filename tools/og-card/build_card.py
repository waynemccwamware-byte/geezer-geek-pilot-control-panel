#!/usr/bin/env python3
"""Builds card.html (link-preview card, Control Panel v1.47, 10-Dec-2026): title + 3-D airstrip, Baja course map,
weather bars, accident funnel, taken from the Control Panel's own card graphics.
Usage: build_card.py ../../site/index.html card.html 12   (12 = 3-D frame baked in so the whole pattern shows; -1 keeps it animated)"""
import re, sys, subprocess
from pathlib import Path
HERE = Path(__file__).parent
src = open(sys.argv[1], encoding='utf-8').read()
def grab(after):
    i = src.index(after); s = src.index('<svg', i); e = src.index('</svg>', s) + 6
    return src[s:e]
def retag(svg, viewbox, par='xMidYMid meet', t=0):
    body = svg[svg.index('>') + 1:-6]
    body = re.sub(r'^\s*<rect width="(400|200)" height="(104|56)" fill="[^"]*"/>', '', body)
    x, y, w, h = viewbox.split()
    inner = f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{viewbox}" overflow="hidden">{body}</svg>'
    return f'<svg data-t="{t}" viewBox="{viewbox}" preserveAspectRatio="{par}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'
mx = grab('Mexican Airstrips for your EFB and Sim<span')
mx = re.sub(r'<rect width="400" height="31.2" fill="url\(#mxaSky\)"/>', '', mx)
mx = re.sub(r'<rect y="31.2" width="400" height="72.8" fill="[^"]*"/>', '', mx)
FRAME = int(sys.argv[3]) if len(sys.argv) > 3 else -1      # -1 keeps the animation (for the MP4); else bake this frame
def bake(svg, k):
    def one(m):
        tag, attrs, name, vals = m.group(1), m.group(2), m.group(3), m.group(4)
        v = vals.split(';')[k]
        attrs = re.sub(rf'\b{name}="[^"]*"', f'{name}="{v}"', attrs)
        return f'<{tag}{attrs}>'
    return re.sub(r'<(\w+)([^>]*)><animate attributeName="(\w+)" dur="[\d.]+s" repeatCount="indefinite" values="([^"]+)"/>', one, svg)
LO, HI, DUR = 12, 30, 12.0   # v1.48: turn limited to frames 12-30 (12 -> 21 -> 30 = 12) so the whole pattern stays in view; 12 s like the course
def limit(svg):
    def one(m):
        vals = m.group(2).split(';')[LO:HI + 1]
        return f'<animate attributeName="{m.group(1)}" dur="{DUR}s" repeatCount="indefinite" values="{";".join(vals)}"/>'
    return re.sub(r'<animate attributeName="(\w+)" dur="[\d.]+s" repeatCount="indefinite" values="([^"]+)"/>', one, svg)
if FRAME >= 0: mx = bake(mx, FRAME)
else: mx = limit(mx)
mx = retag(mx, '28 16 368 88')
em = subprocess.run(['python3', str(HERE / 'em_map.py'), sys.argv[1]], capture_output=True, text=True, check=True).stdout.strip()
em = em.replace('<svg ', '<svg data-t="0" ', 1)
wx = retag(grab('Weather History and Probability</h3>'), '0 0 200 56', 'none')
fu = grab('GA Accident Stats</h3>')
fu = re.sub(r'<text[^>]*>SAFETY WITHIN CATEGORY</text>', '', fu)
fu = re.sub(r'<line x1="186" y1="98" x2="392" y2="98"[^>]*/>', '', fu)
fu = retag(fu, '180 20 216 78')
page = open(HERE / 'card_tpl.html', encoding='utf-8').read()
for k, v in dict(MX=mx, EM=em, WX=wx, FU=fu).items(): page = page.replace(f'<!--{k}-->', v)
open(sys.argv[2], 'w', encoding='utf-8').write(page); print('ok')
