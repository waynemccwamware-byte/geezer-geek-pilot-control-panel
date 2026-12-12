#!/usr/bin/env python3
"""Fly the Route card graphic, ANIMATED (Control Panel v1.51, 12-Dec-2026; from fly-the-route-card.py v1.50).
A Spotlight-style view of the real LOS ANGELES CLASS B 5,000-10,000 shelf north of Santa Monica
(outline from FAA ADDS Class_Airspace, fetched 10-Dec-2026), at a gentle 3-D angle, with the sample
route KSBA HENER/F055 VNY SMO SLI KSNA through it and the aircraft inside at 5,500 ft.
Coastline: hand-traced approximation (Point Dume to Long Beach) for looks only.
Prints the <svg>…</svg> for site/index.html."""
import math, sys
LAT0, LON0 = 34.07, -118.475            # aircraft, on VNY->SMO
KX = 60 * math.cos(math.radians(LAT0))
def xy(lon, lat): return ((lon - LON0) * KX, (lat - LAT0) * 60)
VX = 3.0                                # vertical exaggeration
def z(ft): return ft / 6076.0 * VX

SHELF = [[-118.3633,34.0469],[-118.3847,34.0056],[-118.3695,33.9617],[-118.4564,33.9617],[-118.5425,34.0064],[-118.7453,33.9972],[-118.8897,33.9906],[-118.7033,34.1],[-118.24,34.1]]
OTHERS = [  # other LA Class B sectors nearby: footprint only
 [[-118.25,34.0167],[-118.2311,33.93],[-118.4347,33.9308],[-118.4503,33.7594],[-118.5414,33.7539],[-118.7453,33.9972],[-118.5425,34.0064],[-118.4564,33.9617],[-118.3695,33.9617]],
 [[-118.5414,33.7539],[-118.7064,33.7408],[-118.9075,33.98],[-118.8897,33.9906],[-118.7453,33.9972]],
 [[-118.0608,34.0342],[-118.0303,33.9778],[-118.0311,33.8956],[-118.1806,33.8881],[-118.2311,33.93],[-118.1225,33.9361],[-118.1328,34.0003],[-118.25,34.0167],[-118.3695,33.9617],[-118.3847,34.0056],[-118.3633,34.0469],[-118.24,34.1],[-118.1897,34.1]],
]
COAST = [[-119.30,34.28],[-119.10,34.15],[-118.95,34.04],[-118.806,34.00],[-118.68,34.035],[-118.57,34.04],[-118.498,34.008],[-118.46,33.975],[-118.43,33.93],[-118.39,33.84],[-118.42,33.77],[-118.33,33.72],[-118.28,33.71],[-118.19,33.76],[-118.10,33.74],[-117.90,33.62]]
ROUTE = [(-118.4917,34.2235,5500),(-118.4567,34.0102,5500),(-118.0548,33.7833,4500)]
PRE = [(-119.2277,34.3311,5500)]
AC = (LON0, LAT0, 5500)

# camera: south-southwest of the aircraft, looking NNE and a little down
W, H = 400, 104
tgt = (-5.5, -1.5, z(5000))
az, el, dist, f = math.radians(192), math.radians(30), 34.0, 360
cam = (tgt[0] + dist*math.cos(el)*math.sin(az), tgt[1] + dist*math.cos(el)*math.cos(az), tgt[2] + dist*math.sin(el))
def norm(v): l = math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))
fw = norm(sub(tgt, cam)); rt = norm(cross(fw, (0,0,1))); up = cross(rt, fw)
def P(p):
    d = sub(p, cam); x, y, zz = dot(d, rt), dot(d, up), dot(d, fw)
    zz = max(zz, .5)
    return (W/2 + f*x/zz, H*0.52 - f*y/zz, zz)
def p3(lon, lat, ft): x, y = xy(lon, lat); return P((x, y, z(ft)))
def pts(L): return ' '.join(f'{a:.1f},{b:.1f}' for a, b, *_ in L)

o = []
o.append(f'<svg class="app-preview preview-wide" viewBox="0 0 {W} {H}" role="img" aria-label="Animated: the real Los Angeles Class B shelf from 5,000 to 10,000 feet north of Santa Monica at a gentle 3-D angle; a pulsing dot flies the route from Van Nuys toward Santa Monica at 5,500 feet, the cyan shelf edges turn red and pulse while it is inside, and it descends below the shelf floor heading southeast, the edges turning cyan again">')
o.append('<defs><linearGradient id="ftrSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#22324a"/></linearGradient>'
         '<linearGradient id="ftrGnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f2c20"/><stop offset="1" stop-color="#3a3626"/></linearGradient></defs>')
# horizon
hf = norm((fw[0], fw[1], 0)); hy = P((cam[0] + hf[0]*1e4, cam[1] + hf[1]*1e4, cam[2]))[1]
o.append(f'<rect width="{W}" height="{H}" fill="url(#ftrGnd)"/><rect width="{W}" height="{hy:.1f}" fill="url(#ftrSky)"/>')
# v1.50 (Wayne): a mountain profile along the top edge, the San Gabriels and Santa Monicas behind the shelf (stylized)
import random
random.seed(7)
def ridge(base, amp, step, seed):
    random.seed(seed); y = []; v = 0
    for i in range(0, W + step, step):
        v = .6 * v + random.uniform(-1, 1); y.append((i, base - amp * (0.5 + 0.5 * math.sin(i / 23 + seed) * math.sin(i / 61 + 2 * seed)) - amp * .25 * v))
    return y
o.append(f'<rect width="{W}" height="26" fill="url(#ftrSky)"/>')
for base, amp, step, col, sd in ((24, 18, 8, '#3a3124', 3), (31, 11, 6, '#463b29', 11)):
    r = ridge(base, amp, step, sd)
    o.append(f'<polygon points="0,{base + 8} ' + ' '.join(f'{x:.0f},{y:.1f}' for x, y in r) + f' {W},{base + 8}" fill="{col}"/>')
    o.append(f'<polyline points="' + ' '.join(f'{x:.0f},{y:.1f}' for x, y in r) + '" fill="none" stroke="#6a5a3e" stroke-width=".7" opacity=".6"/>')
    if sd == 3:   # v1.52 (Wayne): snow on the San Gabriels' peaks, glowing from dull to bright and back
        line = lambda x: base - amp * 0.62 + 1.2 * math.sin(x / 9 + 1)
        cap = [(x, min(y, line(x))) for x, y in r] + [(x, line(x)) for x, y in reversed(r)]
        cp = ' '.join(f'{x:.0f},{y:.1f}' for x, y in cap)
        o.append('<defs><filter id="ftrSnowGlow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="2.8"/></filter></defs>')
        o.append(f'<polygon points="{cp}" fill="#ffffff" filter="url(#ftrSnowGlow)" opacity=".2"><animate attributeName="opacity" dur="3.2s" repeatCount="indefinite" values="0;1;0" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></polygon>')
        o.append(f'<polygon points="{cp}" fill="#ffffff" filter="url(#ftrSnowGlow)" opacity=".2"><animate attributeName="opacity" dur="3.2s" repeatCount="indefinite" values="0;1;0" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></polygon>')
        o.append(f'<polygon points="{cp}" fill="#e9eef5" opacity=".6"><animate attributeName="fill" dur="3.2s" repeatCount="indefinite" values="#4f5763;#ffffff;#4f5763" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/><animate attributeName="opacity" dur="3.2s" repeatCount="indefinite" values=".35;1;.35" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></polygon>')
# ocean: south of the coast, out to far south
c = [p3(lo, la, 0) for lo, la in COAST]
sea = c + [p3(COAST[-1][0], 33.0, 0), p3(COAST[0][0], 33.0, 0)]
o.append(f'<polygon points="{pts(sea)}" fill="#0f2236"/>')
o.append(f'<polyline points="{pts(c)}" fill="none" stroke="#b9ad8c" stroke-width=".7" opacity=".7"/>')
for poly in OTHERS:
    o.append(f'<polygon points="{pts([p3(lo,la,0) for lo,la in poly])}" fill="none" stroke="#4a8ae8" stroke-width=".6" opacity=".45"/>')
# shelf
bot = [p3(lo, la, 5000) for lo, la in SHELF]; top = [p3(lo, la, 10000) for lo, la in SHELF]
shadow = [p3(lo, la, 0) for lo, la in SHELF]
o.append(f'<polygon points="{pts(shadow)}" fill="rgba(47,111,208,.10)" stroke="#4a8ae8" stroke-width=".5" stroke-dasharray="2 2" opacity=".7"/>')
o.append(f'<polygon points="{pts(bot)}" fill="rgba(70,125,230,.22)"/>')
n = len(SHELF); walls = []
for i in range(n):
    j = (i+1) % n; q = [bot[i], bot[j], top[j], top[i]]
    walls.append((sum(p[2] for p in q)/4, q))
for _, q in sorted(walls, key=lambda w: -w[0]):
    o.append(f'<polygon points="{pts(q)}" fill="rgba(70,125,230,.16)"/>')

# ---------- v1.51: animated layer ----------
DUR, HOLD = 12.0, 0
def inside(lon, lat):
    c = False; n = len(SHELF)
    for i in range(n):
        (x1, y1), (x2, y2) = SHELF[i], SHELF[(i + 1) % n]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
SMO, SLI = ROUTE[1], ROUTE[2]
EXIT = lerp(SMO, SLI, 0.36)                 # past the shelf's south edge, below its floor
VNYS = lerp(ROUTE[0], SMO, 0.05)            # just south of Van Nuys, outside the shelf (north of it)
# v1.51b (Wayne): constant speed, no pause, and the dot always on the drawn course line. The path is the route itself
# (VNY -> SMO -> toward SLI), sampled at equal distances; the loop starts where the v1.50 aircraft was (on the line, lat 34.07).
u_ac = (LAT0 - ROUTE[0][1]) / (SMO[1] - ROUTE[0][1]); ACL = lerp(ROUTE[0], SMO, u_ac)
legs = [(VNYS, SMO), (SMO, EXIT)]
def hd(a, b): (x1, y1), (x2, y2) = xy(a[0], a[1]), xy(b[0], b[1]); return math.hypot(x2 - x1, y2 - y1)
Ls = [hd(a, b) for a, b in legs]; L = sum(Ls)
def at(sv):
    for (a, b), l in zip(legs, Ls):
        if sv <= l: return lerp(a, b, sv / l)
        sv -= l
    return legs[-1][1]
N = 60; s0 = hd(VNYS, ACL)
svals = [(s0 + k * L / N) % L for k in range(N + 1)]
seg = [at(v) for v in svals]
# hide the dot over the jump from the end of the path back to Van Nuys (the two frames either side of the wrap)
vis = ['1'] * (N + 1)
for k in range(1, N + 1):
    if svals[k] < svals[k - 1]: vis[k - 1] = vis[k] = '0'
inn = [inside(p[0], p[1]) and 5000 <= p[2] <= 10000 for p in seg]
def V(vals): return ';'.join(vals)
def an(attr, vals, mode=''): return f'<animate attributeName="{attr}" dur="{DUR}s" repeatCount="indefinite"{mode} values="{V(vals)}"/>'
DISC = ' calcMode="discrete"'
# route (static), drawn under the shelf top as before
rt_ = PRE + ROUTE; rp = [p3(*r) for r in rt_]
o.append(f'<polyline points="{pts([p3(lo,la,0) for lo,la,_ in rt_])}" fill="none" stroke="#000" stroke-width=".8" opacity=".35"/>')
o.append(f'<polyline points="{pts(rp[:2])}" fill="none" stroke="#ffc72c" stroke-width="2" stroke-linecap="round" opacity=".45"/>')
o.append(f'<polyline points="{pts(rp[1:3])}" fill="none" stroke="#ff2bd6" stroke-width="2.4" stroke-linecap="round"/>')
o.append(f'<polyline points="{pts(rp[2:])}" fill="none" stroke="#29c5f6" stroke-width="2" stroke-linecap="round" opacity=".85"/>')
o.append(f'<polygon points="{pts(top)}" fill="rgba(70,125,230,.26)"/>')
col = ['#ff3a3a' if i else '#33d1ff' for i in inn]
pul = ['1' if i else '0' for i in inn]
# cyan edges outside; red edges (pulsing) while the aircraft is inside
o.append('<g fill="none" stroke-linejoin="round" stroke="#ff3a3a">' + an('stroke', col, DISC))
edges = [f'<polygon points="{pts(top)}" stroke-width="1.1"/>', f'<polygon points="{pts(bot)}" stroke-width="0.8" opacity=".7"/>'] + \
        [f'<line x1="{bot[i][0]:.1f}" y1="{bot[i][1]:.1f}" x2="{top[i][0]:.1f}" y2="{top[i][1]:.1f}" stroke-width="0.7" opacity=".75"/>' for i in range(n)]
o += edges
o.append('</g>')
# a pulsing red glow over the same edges, shown only while inside
o.append('<g fill="none" stroke-linejoin="round" stroke="#ff3a3a" opacity="0">' + an('opacity', pul, DISC))
o.append('<g><animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" values="0.15;0.85;0.15"/>')
o.append(f'<polygon points="{pts(top)}" stroke-width="3.2"/><polygon points="{pts(bot)}" stroke-width="2.4" opacity=".7"/>')
o += [f'<line x1="{bot[i][0]:.1f}" y1="{bot[i][1]:.1f}" x2="{top[i][0]:.1f}" y2="{top[i][1]:.1f}" stroke-width="2" opacity=".75"/>' for i in range(n)]
o.append('</g></g>')
# aircraft per frame
def heading(k):
    a, b = seg[max(0, k - 1)], seg[min(N - 1, k + 1)]
    (x1, y1), (x2, y2) = xy(a[0], a[1]), xy(b[0], b[1]); return math.atan2(x2 - x1, y2 - y1)
k_ = 2.8
def shape(p, hdg):
    s, cs = math.sin(hdg), math.cos(hdg); x0, y0 = xy(p[0], p[1])
    def A(dx, dy, dz=0): return P((x0 + dx*cs + dy*s, y0 - dx*s + dy*cs, z(p[2]) + dz))
    k = k_
    return [[A(0, 1.0*k), A(.12*k, .3*k), A(.12*k, -.9*k), A(0, -1.0*k), A(-.12*k, -.9*k), A(-.12*k, .3*k)],
            [A(-1.05*k, .05*k), A(1.05*k, .05*k), A(1.05*k, -.2*k), A(-1.05*k, -.2*k)],
            [A(-.4*k, -.75*k), A(.4*k, -.75*k), A(.4*k, -.95*k), A(-.4*k, -.95*k)],
            [A(0, -.6*k), A(0, -.98*k), A(0, -.98*k, .35*k), A(0, -.85*k, .35*k)]]
shapes = [shape(p, heading(k)) for k, p in enumerate(seg)]
o.append('<g>' + an('opacity', vis, DISC))
acs = [p3(*p) for p in seg]; gs = [p3(p[0], p[1], 0) for p in seg]
o.append(f'<line x1="{acs[0][0]:.1f}" y1="{acs[0][1]:.1f}" x2="{gs[0][0]:.1f}" y2="{gs[0][1]:.1f}" stroke="#fff" stroke-width=".7" stroke-dasharray="1.6 1.3" opacity=".85">'
         + an('x1', [f'{a[0]:.1f}' for a in acs]) + an('y1', [f'{a[1]:.1f}' for a in acs]) + an('x2', [f'{g[0]:.1f}' for g in gs]) + an('y2', [f'{g[1]:.1f}' for g in gs]) + '</line>')
XS = [f'{a[0]:.1f}' for a in acs]; YS = [f'{a[1]:.1f}' for a in acs]
o.append(f'<circle r="7.5" cx="{XS[0]}" cy="{YS[0]}" fill="#ffd200" fill-opacity="0.65">{an("cx", XS)}{an("cy", YS)}<animate attributeName="r" dur="1.1s" repeatCount="indefinite" values="5.5;10.5;5.5"/></circle>')
o.append(f'<circle r="3.6" cx="{XS[0]}" cy="{YS[0]}" fill="#ffffff" stroke="#10141a" stroke-width="0.8">{an("cx", XS)}{an("cy", YS)}</circle>')
# altitude tag following the aircraft; the number changes in 100 ft steps
tx = [f'{a[0] + 10:.1f}' if a[0] < 320 else f'{a[0] - 66:.1f}' for a in acs]; ty = [f'{a[1] - 26:.1f}' for a in acs]
alts = [f"{int(round(p[2] / 100) * 100):,}'" for p in seg]
o.append(f'<g transform="translate({tx[0]} {ty[0]})"><animateTransform attributeName="transform" type="translate" dur="{DUR}s" repeatCount="indefinite" values="{V([f"{a} {b}" for a, b in zip(tx, ty)])}"/>')
o.append('<rect x="0" y="0" width="56" height="20" rx="3.5" fill="#111821" fill-opacity=".92" stroke="#ff3a3a" stroke-width="1">' + an('stroke-opacity', ['1' if i else '0' for i in inn], DISC) + '</rect>')
for a in sorted(set(alts), key=lambda s: -int(s.replace(',', '').strip("'"))):
    op = ['1' if x == a else '0' for x in alts]
    o.append(f'<text x="28" y="15" font-family="monospace" font-size="15" font-weight="700" fill="#ffd200" text-anchor="middle" opacity="{op[0]}">{an("opacity", op, DISC)}{a}</text>')
o.append('</g></g>')
lab = p3(-118.80, 34.00, 5000)
o.append(f'<rect x="{lab[0]-4:.1f}" y="{lab[1]+3:.1f}" width="150" height="17" rx="3" fill="#111821" fill-opacity=".88"/>')
o.append(f'<text x="{lab[0]+71:.1f}" y="{lab[1]+15.5:.1f}" font-family="monospace" font-size="11" fill="#9cc2ff" text-anchor="middle">LA CLASS B 5,000&#8211;10,000</text>')
o.append('</svg>')
print('\n'.join(o))
