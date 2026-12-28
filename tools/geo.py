"""Mesh building blocks: quads, boxes, walls with holes, library models, lights and colliders."""
import json, math, struct, random, io, pathlib
import numpy as np
from PIL import Image
LIB = pathlib.Path(__import__('os').environ.get('MODEL_STORAGE', '../model-storage'))
TEX = json.load(open('out/tex.json')); MAT = {n: i for i, n in enumerate(TEX['mats'])}; ITEM = TEX['items']
ROOMS = json.load(open('out/rooms.json')); [ITEM.__setitem__(f'room{i}', dict(l=r['l'], x=r['x'] + .001, y=r['y'] + .001, w=.248, h=.248, a=1., m=r['m'])) for i, r in enumerate(ROOMS)]
MSCALE = dict(white=4, concrete=3.6, tile=2., brick=1.6, panel=4, shutter=2.4, wood=1.6, plaster=3.4, paving=2., asphalt=3, slab=1.8, ceiling=2.4, city=48, tactile=1.2, carpet=3, tile2=2., bark=1.1, clad=2.4, stone=2.5)
rnd = random.Random(20)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])
def col(c): return lin(c) if isinstance(c, str) else np.array(c, float) if not np.isscalar(c) else np.full(3, float(c))
class T:  # frame: yaw about +Y then translate
    def __init__(s, x=0, y=0, z=0, yaw=0, deg=True):
        s.t = np.array([x, y, z], float); s.yaw = math.radians(yaw) if deg else yaw; c, n = math.cos(s.yaw), math.sin(s.yaw); s.R = np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]])
    def p(s, v): return np.asarray(v, float) @ s.R.T + s.t
    def d(s, v): return np.asarray(v, float) @ s.R.T
    def at(s, x=0, y=0, z=0, yaw=0): q = T(yaw=0); q.t = s.p([x, y, z]); q.yaw = s.yaw + math.radians(yaw); c, n = math.cos(q.yaw), math.sin(q.yaw); q.R = np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]); return q
W0 = T()
class Soup:
    def __init__(s): s.P, s.N, s.UV, s.C, s.E, s.L, s.I, s.n = [], [], [], [], [], [], [], 0
    def add(s, P, N, UV, C, E, L, I): k = len(P); s.P.append(P); s.N.append(N); s.UV.append(UV); s.C.append(C); s.E.append(E); s.L.append(L); s.I.append(np.asarray(I) + s.n); s.n += k
    def cat(s): return [np.concatenate(x) for x in (s.P, s.N, s.UV, s.C, s.E, s.L, s.I)]
G = {k: Soup() for k in ('static', 'detail', 'ground', 'glass', 'screen', 'win', 'leaf')}
rects, points, mirror, occl, glows, cols, floors, holes, npcs, seats, sounds, sigs, beacons = [], [], [], [], [], [], [], [], [], [], [], [], []
def quad(F, o, u, v, mat='white', c=1., e=0., item=None, sub=None, grp='static', light=None, ms=None, off=(0, 0), refl=True, flip=False, ec=None, crop=None, seed=0.):
    """o corner, u and v edges in frame F. Normal is u x v. e = emission strength."""
    o, u, v = (np.asarray(k, float) for k in (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v)
    if lu < 1e-4 or lv < 1e-4: return
    c = col(c); O = F.p(o); U = F.d(u); V = F.d(v); n = np.cross(U, V); n /= np.linalg.norm(n)
    if sub is None: sub = 1.0 if O[1] < 5 else 2.6
    nu, nv = max(1, math.ceil(lu / sub - .01)), max(1, math.ceil(lv / sub - .01))
    a, b = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); a, b = a.ravel(), b.ravel()
    P = O + a[:, None] * U + b[:, None] * V
    if item:
        it = ITEM[item]; x, y, w, h = it['x'], it['y'], it['w'], it['h']
        if crop: x, y, w, h = x + w * crop[0], y + h * crop[1], w * (crop[2] - crop[0]), h * (crop[3] - crop[1])
        uv = np.stack([x + w * ((1 - a) if flip else a), y + h * (1 - b)], 1); L = it['l']; mean = np.array(it['m'])
    else:
        m = ms or MSCALE[mat]; uh, vh = u / lu, v / lv; uv = np.stack([(o @ uh + a * lu) / m + off[0], -(o @ vh + b * lv) / m + off[1]], 1); uv -= np.floor(uv.min(0)); L = MAT[mat]; mean = np.ones(3) * .75 if mat != 'white' else np.ones(3)
    E = (col(ec) if ec is not None else np.ones(3) if item else c) * e
    i = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1)
    k = len(P); G[grp].add(P, np.tile(n, (k, 1)), uv, np.tile(c if grp != 'win' else [seed, 0, 0], (k, 1)), np.tile(E, (k, 1)), np.full(k, L), q)
    if e > 0:
        if light is None: light = 1.
        if light: rects.append((O, U, V, n, E * mean * light))
        if refl and O[1] > -.5 and abs(n[1]) < .7: mirror.append((O, U, V, E * (1 if item else mean), item, flip, crop))
def box(F, a, b, mat='white', c=1., faces='fblrtd', sub=None, e=0., **k):
    x0, y0, z0 = a; x1, y1, z1 = b; X, Y, Z = x1 - x0, y1 - y0, z1 - z0; kw = dict(mat=mat, c=c, sub=sub, e=e, **k)
    if 'f' in faces: quad(F, (x0, y0, z1), (X, 0, 0), (0, Y, 0), **kw)
    if 'b' in faces: quad(F, (x1, y0, z0), (-X, 0, 0), (0, Y, 0), **kw)
    if 'r' in faces: quad(F, (x1, y0, z1), (0, 0, -Z), (0, Y, 0), **kw)
    if 'l' in faces: quad(F, (x0, y0, z0), (0, 0, Z), (0, Y, 0), **kw)
    if 't' in faces: quad(F, (x0, y1, z1), (X, 0, 0), (0, 0, -Z), **kw)
    if 'd' in faces: quad(F, (x0, y0, z0), (X, 0, 0), (0, 0, Z), **kw)
def collide(F, x0, x1, z0, z1, y0=0, y1=3):
    c = F.p([(x0 + x1) / 2, 0, (z0 + z1) / 2]); cols.append([c[0], c[2], abs(x1 - x0) / 2, abs(z1 - z0) / 2, F.yaw, F.t[1] + y0, F.t[1] + y1])
def floor(F, x0, x1, z0, z1, yA=0, yB=None):  # yA at z0, yB at z1
    yB = yA if yB is None else yB; c = F.p([(x0 + x1) / 2, 0, (z0 + z1) / 2]); floors.append([c[0], c[2], abs(x1 - x0) / 2, abs(z1 - z0) / 2, F.yaw, F.t[1] + yA, F.t[1] + yB])
def wall(F, p0, p1, y0, y1, hs=(), reveal=0, solid=True, rc=None, **k):
    """Wall seen from the side where p0 is on the left. hs = holes (s0,s1,h0,h1), metres along / absolute height."""
    p0, p1 = np.array([p0[0], 0, p0[1]], float), np.array([p1[0], 0, p1[1]], float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; up = np.array([0, 1., 0]); n = np.cross(d, up)
    xs = sorted({0, L, *[min(max(q, 0), L) for h in hs for q in h[:2]]})
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-4: continue
        cut = sorted([(h[2], h[3]) for h in hs if h[0] < b - 1e-4 and h[1] > a + 1e-4]); y = y0
        for h0, h1 in cut + [(y1, y1)]:
            if h0 > y + 1e-4:
                quad(F, p0 + d * a + up * y, d * (b - a), up * (h0 - y), **k)
                if solid: m = F.p(p0 + d * (a + b) / 2); w = F.d(d); cols.append([m[0], m[2], (b - a) / 2, .06, math.atan2(-w[2], w[0]), F.t[1] + y, F.t[1] + h0])
            y = max(y, h1)
    if reveal:
        r = n * reveal; kk = dict(k); kk['c'] = rc if rc is not None else k.get('c', 1.); kk.pop('e', 0); kk['sub'] = kk.get('sub') or 1.6
        for s0, s1, h0, h1 in hs:
            a, b, lo = p0 + d * s0 - r, p0 + d * s1 - r, up * h0; h = up * (h1 - h0)
            quad(F, a + lo, h, r, **kk); quad(F, b + lo, r, h, **kk); quad(F, a + h0 * up + h, d * (s1 - s0), r, **kk)
            if h0 > y0 + .02: quad(F, a + lo, r, d * (s1 - s0), **kk)
def disc(F, x, y, z, r, n=12, mat='white', c=1., e=0., up=1):
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; P = np.array([[x, y, z]] + [[x + r * math.cos(t), y, z + r * math.sin(t)] for t in a]); c = col(c); I = []
    for i in range(n): j = (i + 1) % n; I += [0, j + 1, i + 1] if up > 0 else [0, i + 1, j + 1]
    k = len(P); G['static'].add(F.p(P), np.tile([0, up, 0.], (k, 1)), P[:, [0, 2]] / MSCALE[mat], np.tile(c, (k, 1)), np.tile(c * e, (k, 1)), np.full(k, MAT[mat]), I)
def lathe(F, prof, n=14, mat='white', c=1., e=0., item=None, arc=(0, 2 * math.pi), smooth=True, grp='static', ec=None):
    """prof = [(r,y)...] bottom to top. item wraps once round."""
    if max(q[0] for q in prof) > .12: n = max(n, 22)
    A = np.linspace(*arc, n + 1); prof = np.array(prof, float); hy = prof[:, 1]; t = (hy - hy.min()) / (np.ptp(hy) or 1); P, N, UV, I = [], [], [], []
    for j, (r, y) in enumerate(prof):
        q0, q1 = prof[max(j - 1, 0)], prof[min(j + 1, len(prof) - 1)]; sl = q1 - q0; nr, ny = sl[1], -sl[0]; m = math.hypot(nr, ny) or 1
        for i, a in enumerate(A):
            P.append([r * math.sin(a), y, r * math.cos(a)]); N.append([nr / m * math.sin(a), ny / m, nr / m * math.cos(a)]); f = i / n
            if item: it = ITEM[item]; UV.append([it['x'] + it['w'] * f, it['y'] + it['h'] * (1 - t[j])])
            else: UV.append([f * 2 * math.pi * max(prof[:, 0]) / MSCALE[mat], -y / MSCALE[mat]])
    w = n + 1
    for j in range(len(prof) - 1):
        for i in range(n): a, b, c0, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i; I += [a, b, c0, a, c0, d]
    k = len(P); c = col(c); L = ITEM[item]['l'] if item else MAT[mat]; E = (col(ec) if ec is not None else np.ones(3) if item else c) * e
    G[grp].add(F.p(P), F.d(N), np.array(UV), np.tile(c, (k, 1)), np.tile(E, (k, 1)), np.full(k, L), I)
def tube(F, pts, r=.03, n=4, c=.1, mat='white', e=0.):
    pts = np.array(pts, float); P, N, I = [], [], []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(d, a)
        for k in range(n): t = 2 * math.pi * k / n; q = a * math.cos(t) + b * math.sin(t); P.append(p + q * r); N.append(q)
    for i in range(len(pts) - 1):
        for k in range(n): a0, b0 = i * n + k, i * n + (k + 1) % n; I += [a0, a0 + n, b0 + n, a0, b0 + n, b0]
    k = len(P); c = col(c); P = np.array(P); 
    # make sure winding faces out
    f = np.array(I).reshape(-1, 3); fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); s = np.sum(fn * np.array(N)[f[:, 0]], 1); 
    if np.sum(s) < 0: f = f[:, ::-1]
    G['static'].add(F.p(P), F.d(N), np.zeros((k, 2)) + .5, np.tile(c, (k, 1)), np.tile(c * e, (k, 1)), np.full(k, MAT[mat]), f.ravel())
def wire(F, a, b, sag=.5, r=.012, seg=8, c=.02): t = np.linspace(0, 1, seg + 1)[:, None]; a, b = np.array(a, float), np.array(b, float); p = a + (b - a) * t; p[:, 1] -= sag * 4 * (t * (1 - t))[:, 0]; tube(F, p, r, 3, c)
# ---------- library models
PAL = np.asarray(Image.open(LIB / 'packs/palette.png').convert('RGBA')) / 255.; PEM = np.asarray(Image.open(LIB / 'packs/palette_emissive.png').convert('RGB')) / 255.
s2l = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
CAT = json.load(open(LIB / 'catalog.json'))['models']; _c = {}
def rdglb(name):
    b = (LIB / f"packs/{CAT[name]['pack']}/{name}.glb").read_bytes(); l = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + l]); B = b[28 + l:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; r = np.frombuffer(B, {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)); return r.reshape(-1, k) if k > 1 else r
    return j, acc
def palcol(uv): x = np.clip((uv * 128).astype(int), 0, 127); return s2l(PAL[x[:, 1], x[:, 0], :3]), s2l(PEM[x[:, 1], x[:, 0]]), PAL[x[:, 1], x[:, 0], 3]
def qmat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def model(name, pose=None):
    """-> list of parts (P,N,C,E,A,I,node). pose = {node: quaternion}"""
    if (name, bool(pose)) in _c: return _c[name, bool(pose)]
    j, acc = rdglb(name); out = []
    def walk(i, R, t):
        nd = j['nodes'][i]; r = qmat((pose or {}).get(nd['name'], nd.get('rotation', [0, 0, 0, 1]))); t2 = t + R @ np.array(nd.get('translation', [0, 0, 0]), float); R2 = R @ r * np.array(nd.get('scale', [1, 1, 1]))
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']: A = p['attributes']; C, E, al = palcol(acc(A['TEXCOORD_0'])); g = j['materials'][p['material']]['name'] == 'PaletteGlass'; out.append((acc(A['POSITION']) @ R2.T + t2, acc(A['NORMAL']) @ R2.T, C, E, g, acc(p['indices']).astype(int), nd['name']))
        for k in nd.get('children', []): walk(k, R2, t2)
    for i in j['scenes'][0]['nodes']: walk(i, np.eye(3), np.zeros(3))
    _c[name, bool(pose)] = out; return out
def size(name): return CAT[name]['size']
SCREEN = dict(cabinet_blue=(.28, 1.216, .227, 1.625, .132), cabinet_purple=(.28, 1.216, .227, 1.625, .132), cabinet_red=(.28, 1.216, .227, 1.625, .132), cabinet_racing=(.32, 1.24, -.322, 1.66, -.322), cabinet_dance=(.5, 1.05, -.326, 1.65, -.326)); SCREEN_N = [0]
used = set(); CUSTOM = {}; DULL = {}
from refine import smooth_part
SHARP = ('shrine', 'torii', 'phone_booth', 'bus_stop', 'crate', 'shelf', 'asian_wall', 'atm', 'gondola', 'dryer', 'washing', 'manhole', 'cabinet', 'books')  # flat-sided things: only shallow facets are rounded
_sm = {}
def rounded(name):
    if name not in _sm: t = 38 if any(q in name for q in SHARP) else 62; b = max(size(name)); n = sum(len(q[5]) for q in model(name)) // 3; lv = 0 if n > 1000 else 1 if n > 420 else 2; _sm[name] = [(*smooth_part(name, k, P, N, C, E, I, t, lv, max(.003, b * .003)), g) if not g else (P, N, C, E, I, g) for k, (P, N, C, E, g, I, _) in enumerate(model(name))]
    return _sm[name]
def put(F, name, x=0, y=0, z=0, yaw=0, s=1., tint=None, em=2.2, solid=None, light=1., glass=True, desat=0):
    """Place a library model. solid adds a box collider."""
    if name in CUSTOM: return CUSTOM[name](F.at(x, y, z, yaw), name, s, tint=tint, light=light, solid=solid)
    used.add(name); g_ = 'detail' if max(size(name)) * (s if np.isscalar(s) else max(s)) < 1.45 else 'static'; Q = F.at(x, y, z, yaw); sc = np.array(s if not np.isscalar(s) else [s] * 3, float); pw = np.zeros(3); ctr = np.zeros(3); wsum = 0; rad = .1; lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for P, N, C, E, I, g in rounded(name):
        P = P * sc; lo, hi = np.minimum(lo, P.min(0)), np.maximum(hi, P.max(0))
        ds = desat or DULL.get(name, .55 if CAT[name]['pack'] == 'shop' and ('cloth' in name or 'mannequin' in name or 'shoe' in name) else .22); C = (C * (1 - ds) + (C @ [.3, .55, .15])[:, None] * ds) * (1 if desat else .9)
        if tint is not None: C = C * col(tint)
        k = len(P)
        if g:
            if glass: G['glass'].add(Q.p(P), Q.d(N), np.zeros((k, 2)), C, E, np.zeros(k), I)
            continue
        G[g_].add(Q.p(P), Q.d(N), np.full((k, 2), .5), C, E * em, np.zeros(k), I)
        if E.max() > .05 and em * light > 0:
            f = I.reshape(-1, 3); ar = np.linalg.norm(np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]), axis=1) / 2; ee = E[f[:, 0]] * em * ar[:, None]; w = ee.sum(1)
            if w.sum() > 1e-4: cen = P[f].mean(1); pw += ee.sum(0); ctr += (cen * w[:, None]).sum(0); wsum += w.sum(); q = cen[w > 0]; rad = max(rad, np.linalg.norm(q - (cen * w[:, None]).sum(0) / w.sum(), axis=1).max())
    if name in SCREEN:
        w, y0, z0, y1, z1 = SCREEN[name]; quad(Q, np.array([-w, y0, z0 + .004]) * sc, np.array([2 * w, 0, 0]) * sc, np.array([0, y1 - y0, z1 - z0]) * sc, item=f'game{SCREEN_N[0] % 4 if "racing" not in name and "dance" not in name else 2 if "racing" in name else 3}', e=1.1, light=1.2, sub=1, grp='detail'); SCREEN_N[0] += 1
    if wsum > 1e-3: points.append((Q.p(ctr / wsum), pw / 4 * light, min(rad + .15, 1.2)))
    if solid or (solid is None and size(name)[1] * sc[1] > .45 and max(size(name)[0], size(name)[2]) > .25 and hi[1] - lo[1] > .4): collide(Q, lo[0], hi[0], lo[2], hi[2], lo[1], hi[1])
    return Q
def glow(p, r, c, k=1.): glows.append([*p, r, *(col(c) * k)])
