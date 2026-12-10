#!/usr/bin/env python3
"""Records card.html's 12 s loop (3-D airstrip turning, course drawing over Baja) as site/og-video.mp4 for iMessage
(og:video; other apps keep og-image.png). Control Panel v1.48, 10-Dec-2026.
Usage: python3 build_card.py ../../site/index.html anim.html -1
       python3 render_video.py anim.html ../../site/og-video.mp4 [es]
Needs playwright + Chrome and ffmpeg. Optional PLEX_DIR = folder holding @fontsource ibm-plex-sans (if Google Fonts is unreachable)."""
import asyncio, os, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright
SRC, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
ES = len(sys.argv) > 3 and sys.argv[3] == 'es'
FPS, DUR, W, H = 24, 12.0, 1200, 630
async def main(tmp):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        await pg.goto(SRC.as_uri() + ('#es' if ES else ''))
        if os.environ.get('PLEX_DIR'):
            d = Path(os.environ['PLEX_DIR'])
            await pg.add_style_tag(content=f"@font-face{{font-family:'IBM Plex Sans';font-weight:700;src:url({(d / 'ibm-plex-sans-latin-700-normal.woff2').as_uri()})}}")
        await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelectorAll('svg[data-t]').forEach(s => s.pauseAnimations())")
        for i in range(int(FPS * DUR)):
            t = i / FPS
            await pg.evaluate(f"document.querySelectorAll('svg[data-t]').forEach(s => s.setCurrentTime({t}))")
            await pg.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            await pg.screenshot(path=f'{tmp}/f{i:04d}.png')
        await b.close()
with tempfile.TemporaryDirectory() as tmp:
    asyncio.run(main(tmp))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{tmp}/f%04d.png',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-profile:v', 'main', '-pix_fmt', 'yuv420p', '-crf', '30',
                    '-tune', 'animation', '-movflags', '+faststart', '-an', str(OUT)], check=True)
print(OUT, OUT.stat().st_size)
