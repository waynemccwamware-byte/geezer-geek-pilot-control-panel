#!/usr/bin/env python3
"""Course map for the link-preview card: the Emergency Airstrips card route over all of Baja, no sea, cut edges faded.
Usage: em_map.py site/index.html  (prints <svg>). pip: shapely."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
from shapely.geometry import shape, box
from shapely.validation import make_valid
# Same frame as the Emergency Airstrips card (lon/lat -> card units), fitted from its KSDM and MMPE positions
# (31.1,19.0) and (94.2,43.5); the card's own coastline matches Natural Earth to ~0.003 deg median.
a, b, c, d = 17.174325390593445, 2040.1506778415028, -20.071997024428907, 672.7912291107878
X = lambda lon: a*lon+b; Y = lambda lat: c*lat+d
W, E, S, N = -118.4, -108.4, 22.55, 33.3
L = json.load(open(HERE / 'baja-land.geojson'))
g = make_valid(shape(L['geometry'])).intersection(box(W-1, S-1, E+1, N+1)).simplify(0.01)
polys = getattr(g, 'geoms', [g])
def ring(cs): return 'M' + ' L'.join(f'{X(x):.1f} {Y(y):.1f}' for x,y in cs) + ' Z'
dd = ' '.join(ring(p.exterior.coords) for p in polys if p.geom_type == 'Polygon' and p.area > 0.002)
vx, vy, vw, vh = X(W), Y(N), X(E)-X(W), Y(S)-Y(N)
fx, fy = vw*0.10, vh*0.06
src = open(sys.argv[1]).read()
i = src.index('Planning Emergency Airstrips in Mexico<span'); s0 = src.index('<svg', i); s1 = src.index('<text data-es="RUTA"', s0)
body = src[src.index('>', s0)+1:s1]
body = re.sub(r'<rect width="400" height="104" fill="[^"]*"/>', '', body)
body = re.sub(r'<clipPath id="eamMap">.*?</clipPath>', '', body, flags=re.S)
body = body.replace('<g clip-path="url(#eamMap)">', '<g>', 1)
body = re.sub(r'<rect x="6" y="6" width="174.4" height="92" fill="[^"]*"/>', '', body, count=1)
body = re.sub(r'<path d="M[^"]*" fill="#24251c"[^>]*/>', '', body, count=1)
land = (f'<defs><filter id="fz" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{min(fx,fy)*0.75:.1f}"/></filter>'
        f'<mask id="fade" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}"><rect x="{vx+fx:.1f}" y="{vy+fy:.1f}" width="{vw-2*fx:.1f}" height="{vh-2*fy:.1f}" fill="#fff" filter="url(#fz)"/></mask></defs>'
        f'<path d="{dd}" fill="#2c2d22" stroke="#4a4b38" stroke-width="0.5" mask="url(#fade)"/>')
out = f'<svg viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">{land}{body}</svg>'
print(out)
