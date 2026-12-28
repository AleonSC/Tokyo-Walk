"""Better versions of some library props: leafy trees and plants, real bicycles, vending machines and fridges with rendered fronts."""
import json, math, os, subprocess, numpy as np
import geo
from geo import *
LF = MAT['leaf']; CELL = [(.01, .10, .97, .74), (.01, .10, .99, .80), (.02, .08, .98, .74), (.08, .20, .99, .82)]  # used part of each spray cell
rg = np.random.default_rng(77)
def card(Q, base, up, w, cell, c, n, h=None, flip=None):
    """One leafy spray: base point, growing direction, width in metres."""
    x0, y0, x1, y1 = CELL[cell]; h = h or w * (y1 - y0) / (x1 - x0); up = up / np.linalg.norm(up); side = np.cross(up, rg.normal(size=3)); side /= np.linalg.norm(side); ox, oy = cell % 2 * .5, cell // 2 * .5
    a = np.array([base - side * w / 2, base + side * w / 2, base + side * w / 2 + up * h, base - side * w / 2 + up * h]); u = np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]) * .5 + [ox, oy]
    if rg.random() < .5: u[:, 0] = u[[1, 0, 3, 2], 0]
    N = np.tile(n / np.linalg.norm(n), (4, 1)); G['leaf'].add(Q.p(a), Q.d(N), u, np.array([col(c) * k for k in (.55, .55, 1., 1.)]), np.zeros((4, 3)), np.full(4, LF), [0, 1, 2, 0, 2, 3])
def limb(Q, pts, rs, n=9, mat='bark', c='#6b5646', grp='static'):
    pts = np.array(pts, float); P, N, UV, I = [], [], [], []; L = 0; a = None
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]) if a is None else a - d * (a @ d); a /= np.linalg.norm(a); b = np.cross(d, a); L += np.linalg.norm(p - pts[i - 1]) if i else 0
        for k in range(n + 1): t = 2 * math.pi * k / n; q = a * math.cos(t) + b * math.sin(t); P.append(p + q * rs[i]); N.append(q); UV.append([k / n * max(1, round(2 * math.pi * rs[0] / MSCALE[mat] * 2)) / 2, -L / MSCALE[mat]])
    w = n + 1
    for i in range(len(pts) - 1):
        for k in range(n): I += [i * w + k, i * w + k + 1, (i + 1) * w + k + 1, i * w + k, (i + 1) * w + k + 1, (i + 1) * w + k]
    k = len(P); P, N = np.array(P), np.array(N); f = np.array(I).reshape(-1, 3); s = np.sum(np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]) * N[f[:, 0]], 1).sum(); f = f if s > 0 else f[:, ::-1]
    uv = np.array(UV); uv[:, 1] -= math.floor(uv[:, 1].min()); G[grp].add(Q.p(P), Q.d(N), uv, np.tile(col(c), (k, 1)), np.zeros((k, 3)), np.full(k, MAT[mat]), f.ravel())
def tree(Q, h=5., cols_=('#e39a24', '#d9791c', '#c95a18', '#e8b23a'), r=.13, spread=1., cells=(0, 1), per=4, size_=1.05):
    tips = []; r *= h / 5
    def grow(p, d, L, rad, k):
        q = [p]; dd = d
        for _ in range(3): dd = dd + rg.normal(0, .13, 3) + [0, .05, 0]; dd /= np.linalg.norm(dd); q.append(q[-1] + dd * L / 3)
        limb(Q, q, np.linspace(rad, rad * .62, 4), 9 if k > 1 else 5); tips.append((q[-1], dd, k)); k < 2 and tips.append((q[2], dd, k))
        if k: m = 3 if k < 3 else 4; ph = rg.uniform(0, 6.28); ax = np.cross(dd, [0.3, .2, 1]); ax /= np.linalg.norm(ax); ay = np.cross(dd, ax); [grow(q[-1] - dd * L * rg.uniform(0, .18), (dd * .9 + (ax * math.cos(ph + j * 6.283 / m) + ay * math.sin(ph + j * 6.283 / m)) * rg.uniform(.5, .85) * spread) / 1.2, L * rg.uniform(.62, .8), rad * .6, k - 1) for j in range(m)]
    t = h * .34; limb(Q, [[0, -.05, 0], [0, .12, 0], [.02, t * .5, .01], [.0, t, .03]], [r * 1.7, r * 1.15, r, r * .92], 12); ph = rg.uniform(0, 6)
    for j in range(5): a = ph + j * 1.2566; grow(np.array([0, t - .1, .03]), np.array([math.cos(a) * .75 * spread, .85, math.sin(a) * .75 * spread]), h * .23, r * .62, 2)
    C = np.array([p for p, _, _ in tips]); ce = C.mean(0) - [0, h * .06, 0]; R = np.linalg.norm(C - ce, axis=1).max()
    for p, d, k in tips:
        if k == 2: continue
        o = (p - ce) / R
        for _ in range(per if k == 0 else 2): u = d * .5 + o * .7 + rg.normal(0, .45, 3) + [0, .1, 0]; w = size_ * h / 5 * rg.uniform(.8, 1.2); f = .45 + .6 * min(1, np.linalg.norm(o)) * (1 if o[1] > -.2 else .8); card(Q, p - u / np.linalg.norm(u) * w * .18, u, w, rg.choice(cells), col(rg.choice(cols_)) * f * rg.uniform(.85, 1.1), o + [0, .45, 0] + rg.normal(0, .25, 3))
    glx = R; return glx
def shrub(Q, x0, x1, z0, z1, y, h, n, cols_=('#3f6a26', '#4d7a2c', '#2f5522', '#5b8432'), cell=(3, 1), flowers=()):
    for i in range(n): x, z = rg.uniform(x0, x1), rg.uniform(z0, z1); o = np.array([(x - (x0 + x1) / 2) / max(x1 - x0, .1), .9, (z - (z0 + z1) / 2) / max(z1 - z0, .1)]) + rg.normal(0, .25, 3); w = h * rg.uniform(1.1, 1.6); card(Q, np.array([x, y - .03, z]), o * [1.3, 1, 1.3], w, rg.choice(cell), rg.choice(cols_), o + [0, .5, 0])
    for i, c in enumerate(flowers): x, z = rg.uniform(x0, x1), rg.uniform(z0, z1); o = np.array([rg.normal(0, .4), 1, rg.normal(0, .4)]); card(Q, np.array([x, y + h * .42, z]), o, h * .62, 3, c, o)
def _s(s): return (np.array(s, float) if not np.isscalar(s) else np.full(3, float(s)))
def p_tree(Q, name, s, **k): s = float(np.mean(_s(s))); (tree(Q, 5.0 * s) if 'oak' in name else tree(Q, 3.6 * s, ('#b3261a', '#c43a1e', '#9a1c18', '#d0581f'), .12, 1.15))
def p_planter(Q, name, s, **k):
    W, H, D = np.array(size(name)) * _s(s); H = .46 * _s(s)[1]; x, z = W / 2, D / 2; box(Q, (-x, 0, -z), (x, H, z), mat='concrete', c='#a39d92', faces='fblr'); quad(Q, (-x, H, z), (W, 0, 0), (0, 0, -D), mat='concrete', c='#b0aa9f'); box(Q, (-x + .06, H - .02, -z + .06), (x - .06, H + .005, z - .06), mat='bark', c='#3a2a1e', faces='t'); collide(Q, -x, x, -z, z, 0, .9)
    shrub(Q, -x + .14, x - .14, -z + .12, z - .12, H, .34, int(16 * W / 1.2) + 8, flowers=[rg.choice(['#f2a6bc', '#f7f0e6', '#e2506e', '#f2c23a']) for _ in range(9)])
def p_pot(Q, name, s, **k):
    s = float(np.mean(_s(s))); big = 'monstera' in name; r = .17 if big else .15; h = .30 if big else .24; f = Q.at(); c = rg.choice(['#a8583a', '#8c8880', '#3c4448', '#c2b8a4']); lathe(f, np.array([(r * .72, 0), (r * .78, .015), (r * .96, h * .82), (r * 1.06, h * .84), (r * 1.06, h), (r * .92, h), (r * .9, h - .03), (.004, h - .03)]) * s, 18, mat='concrete', c=c)
    m = 11 if big else 8; H = (.75 if big else .42) * s
    for i in range(m): a = i * 2.4; o = np.array([math.cos(a) * .55, 1, math.sin(a) * .55]) + rg.normal(0, .18, 3); card(Q, np.array([math.cos(a) * r * .3, h - .04, math.sin(a) * r * .3]) * s, o, H * rg.uniform(1., 1.35), rg.choice((1, 3) if not big else (3, 0)), rg.choice(['#3f6d28', '#4f8030', '#2f5a24']), o + [0, .3, 0])
def p_bamboo(Q, name, s, **k):
    W, H, D = np.array(size(name)) * _s(s)
    for i in range(13):
        x, z = rg.uniform(-W / 2, W / 2) * .8, rg.uniform(-D / 2, D / 2) * .8; h = rg.uniform(2.9, 4.6); lean = rg.normal(0, .22, 2); r = rg.uniform(.02, .036); pt = [[x + lean[0] * t * t, h * t, z + lean[1] * t * t] for t in np.linspace(0, 1, 7)]; limb(Q, pt, np.linspace(r, r * .45, 7), 7, 'white', rg.choice(['#5d7a34', '#6c8a3c', '#4c6a30']))
        for t in np.linspace(.38, 1, 7): p = np.array([x + lean[0] * t * t, h * t, z + lean[1] * t * t]); a = rg.uniform(0, 6.28); o = np.array([math.cos(a), .35 + t * .4, math.sin(a)]); card(Q, p, o, rg.uniform(.6, .95), 2, rg.choice(['#5a8a34', '#6d9a3e', '#46742c']), o + [0, .4, 0])
def bike_mesh():
    f = 'out/bike.npz'
    if os.path.exists(f): z = np.load(f); return z['P'], z['N'], z['C'], z['M'], z['I']
    sys_ = __import__('sys'); sys_.argv, av = ['x'], sys_.argv; import importlib.util as iu; src = open('tools/actors.py').read(); ns = {}; exec(src[:src.index('# per model:')], ns); sys_.argv = av
    P, N, uv, I, _ = ns['load']('bicycle')[0]; im = np.asarray(Image.open(next(ns['A'].glob('bicycle*')) / 'tex0.png').convert('RGB')) / 255.; n = len(im); C = geo.s2l(im[(uv[:, 1] % 1 * n).astype(int) % n, (uv[:, 0] % 1 * n).astype(int) % n]); P = P - [(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min(), (P[:, 2].min() + P[:, 2].max()) / 2]; P *= 1.72 / np.ptp(P[:, 2])
    M = ((C.max(1) - C.min(1)) / (C.max(1) + 1e-3) > .45) & (C[:, 1] > C[:, 0] * 1.5); P.astype('<f4').tofile('out/veh/bike.p'); np.c_[N, C, M].astype('<f4').tofile('out/veh/bike.a'); I.astype('<u4').tofile('out/veh/bike.i'); json.dump([dict(f='out/veh/bike', w=[.3, .3, .3, .5, .5, .5, .5], t=[3600], e=.05)], open('out/veh/bj.json', 'w')); print(subprocess.run(['node', 'tools/simp.mjs', 'out/veh/bj.json'], capture_output=True, text=True).stdout)
    I = np.fromfile('out/veh/bike.o0', '<u4').astype(int); v, I = np.unique(I, return_inverse=True); np.savez(f, P=P[v], N=N[v], C=C[v], M=M[v], I=I.ravel()); return bike_mesh()
def p_bike(Q, name, s, solid=None, **k):
    P, N, C, M, I = bike_mesh(); s = float(np.mean(_s(s))) * (.8 if 'kids' in name else 1); R = Q.at(0, 0, 0, 90) if size(name)[0] > size(name)[2] else Q; c = col(dict(bicycle_road='#b8261c', bicycle_blue='#20488a', bicycle_kids='#c9a227')[name]) if rg.random() < .6 else col(rg.choice(['#e4e0d4', '#1a1c1e', '#3a5a40', '#8a8f94'])); lum = C.mean(1, keepdims=True) / .28; C = np.where(M[:, None], c * np.clip(lum, .5, 1.5), C); k = len(P); G['detail'].add(R.p(P * s), R.d(N), np.full((k, 2), .5), C, np.zeros((k, 3)), np.zeros(k), I); (solid is None or solid) and collide(R, -.25, .25, -.85 * s, .85 * s, 0, 1)
def p_vend(Q, name, s, tint=None, light=1., **k):
    t = np.array(tint if tint is not None else (1, 1, 1), float); v = 2 if t[2] > 1.2 else 1 if t[1] > 1.1 else int(rg.integers(0, 2)); body = ['#c8141a', '#e8e9ea', '#1346a0'][v]; W, H, D = .5, 1.85, .34; box(Q, (-W, .04, -D), (W, H, D), c=body, faces='lrtb'); box(Q, (-W + .03, 0, -D + .03), (W - .03, .04, D - .05), c=.03, faces='flr'); quad(Q, (-W, .04, D), (2 * W, 0, 0), (0, H - .04, 0), item=f'vend{v}', e=.5, light=light * .7); collide(Q, -W, W, -D, D, 0, H)
def p_fridge(Q, name, s, light=1., **k):
    W, H, D = np.array(size(name)) * _s(s) / 2; H *= 2; box(Q, (-W, 0, -D), (W, H, D), c=.10, faces='lrtb'); box(Q, (-W, 0, D - .05), (W, .12, D), c=.06, faces='f'); quad(Q, (-W, H - .16, D), (2 * W, 0, 0), (0, .16, 0), c='#1f6fd0', e=.5, light=.2); quad(Q, (-W + .04, .14, D - .02), (2 * W - .08, 0, 0), (0, H - .32, 0), item='fridge', e=.85, light=light * .5); [box(Q, (x0, .12, D - .02), (x1, H - .16, D + .012), c=.05, faces='flr') for x0, x1 in ((-W, -W + .045), (W - .045, W))]; tube(Q, [(W - .09, .75, D + .05), (W - .09, 1.35, D + .05)], .012, 6, .6); collide(Q, -W, W, -D, D, 0, H)
def p_ac(Q, name, s, **k):
    W, H, D = np.array([.82, .62, .30]) * float(np.mean(_s(s))) / .75; c = rg.choice(['#cfc9ba', '#d6d3ca', '#b9b3a4']); box(Q, (-W / 2, .03, -D / 2), (W / 2, H, D / 2), c=c, faces='lrtb', sub=3); quad(Q, (-W / 2, 0, D / 2), (W, 0, 0), (0, H, 0), item='ac', c=.92, sub=3); tube(Q, [(W / 2 + .01, .12, 0), (W / 2 + .06, .10, -.02), (W / 2 + .07, .0, -D / 2), (W / 2 + .07, -.4, -D / 2 - .06)], .016, 5, '#8d877a')
def p_wash(Q, name, s, **k):
    W, H, D = np.array(size(name)) * _s(s); box(Q, (-W / 2, 0, -D / 2), (W / 2, H, D / 2), c=.72, faces='lrt', sub=2); quad(Q, (-W / 2, 0, D / 2), (W, 0, 0), (0, H, 0), item='dryer' if 'dryer' in name else 'washer', c=1., e=.04, light=0); H > .4 and collide(Q, -W / 2, W / 2, -D / 2, D / 2, 0, H)
def p_atm(Q, name, s, light=1., **k):
    W, H, D = np.array(size(name)) * _s(s); box(Q, (-W / 2, 0, -D / 2), (W / 2, H, D / 2), c=.68, faces='lrtb', sub=2); quad(Q, (-W / 2, 0, D / 2), (W, 0, 0), (0, H, 0), item='atm', e=.55, light=light * .5); collide(Q, -W / 2, W / 2, -D / 2, D / 2, 0, H)
CUSTOM = dict(street_ac_unit=p_ac, bath_washing_machine=p_wash, bath_dryer=p_wash, shop_atm=p_atm, tree_oak_autumn=p_tree, asian_cherry_tree=p_tree, street_planter=p_planter, decor_plant_pot=p_pot, plant_leafy_monstera=p_pot, bamboo_grove=p_bamboo, bicycle_road=p_bike, bicycle_blue=p_bike, bicycle_kids=p_bike, street_vending=p_vend, shop_drinks_fridge=p_fridge)
geo.CUSTOM.update(CUSTOM)
