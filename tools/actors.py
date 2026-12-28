"""Vehicles: open (CC-BY) models, hidden parts removed, thinned to three levels of detail, plus a commuter train built here."""
import json, math, os, pathlib, subprocess, sys, numpy as np
from PIL import Image
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
A = pathlib.Path(os.environ.get('PEOPLE_ASSETS', '../assets')) / 'vd'; NP = len(json.load(open('site/data/people.json'))['people']); TMP = pathlib.Path('out/veh'); TMP.mkdir(exist_ok=True)
MATTE, PAINT, GLASS, CHROME, HEAD, TAIL, TEXD, TEXP, TEXE = range(9); L_TAXI, L_MINI, L_TRUCK, L_MISC = (NP + i for i in range(4))
def qm(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def load(name):
    d = next(A.glob(name + '*')); J = json.load(open(d / 'scene.json')); out = []; ch = {c for n in J['nodes'] for c in n['c']}
    def walk(i, M):
        n = J['nodes'][i]; m = np.eye(4); m[:3, :3] = qm(n['r']) * np.array(n['s']); m[:3, 3] = n['t']; M = M @ m
        if n['mesh'] >= 0:
            for p in J['meshes'][n['mesh']]:
                g = lambda k, c, t='<f4': np.fromfile(d / p['attr'][k][0], t).reshape(-1, c) if k in p['attr'] else None
                P = g('POSITION', 3); N = g('NORMAL', 3); R = np.linalg.inv(M[:3, :3]).T; N = N @ R.T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; uv = g('TEXCOORD_0', 2); I = np.fromfile(d / p['attr']['index'][0], '<u4').reshape(-1, 3).astype(int)
                if np.linalg.det(M[:3, :3]) < 0: I = I[:, ::-1]
                out.append([P @ M[:3, :3].T + M[:3, 3], N, uv if uv is not None else np.zeros((len(P), 2)), I, J['materials'][p['mat']]['name']])
        for c in n['c']: walk(c, M)
    for i in range(len(J['nodes'])): i not in ch and walk(i, np.eye(4))
    return out
# per model: file, heading of its nose, length in metres, per-material (kind, colour, gloss, layer) with None = left out
TX = lambda k, l, g=.3: (k, '#ffffff', g, l); B = (MATTE, '#0b0b0c', .25, -1); GL = (GLASS, '#050608', 1., -1); CH = (CHROME, '#c4c8cc', .8, -1); TY = (MATTE, '#0c0c0d', .03, -1); GB = (MATTE, '#060607', .8, -1)
MODELS = [
    dict(name='taxi', f='carbon-motors', yaw=0, L=4.75, mats={'': TX(TEXP, L_TAXI, .55)}, lod=(1564, 700, 330), paint=['#d98a06', '#d98a06', '#0f1c3c', '#12161c', '#1d6b3c'], gl=[.66, .66, .92, 2.36]),
    dict(name='saloon', f='gourami', yaw=180, L=4.95, lod=(11000, 2600, 700), mats=dict(Paint=(PAINT, '#ffffff', .7, -1), Mesh=B, MatteBlack=B, Chrome=CH, material=(HEAD, '#fff6e8', 1, -1), Glass=GL, RearLightInner=(TAIL, '#ff1408', 1, -1), RearLED=(TAIL, '#ff1408', 1, -1), IndicatorLED=(MATTE, '#c04a06', .5, -1), GlossBlack=GB, Tire=TY, BrakeDisc=CH, SilverWheel=CH, BlackWheel=(CHROME, '#55585c', .5, -1), Caliper=(MATTE, '#7a0c0c', .4, -1), NumberPlateF='plate', NumberPlateR='plate'), paint=['#e8e8e6', '#0a0b0d', '#9a9fa4', '#0c1a3a', '#5a0c12', '#2c3033', '#e8e8e6'], gl=[.72, .66, .84, 2.4]),
    dict(name='suv', f='car-e2a25f0d', yaw=0, L=4.75, lod=(10000, 2400, 700), mats=dict(Team3_Sanchez_Wheels='wheel', Team3_Sanchez_Light=(HEAD, '#fff6e8', 1, -1), Team3_Sanchez_CarBody=(PAINT, '#ffffff', .7, -1), Team3_Sanchez_ReflectiveTing=CH, Team_Sanchez_Window=GL, Team3_Sanchez_Reflective_ting=None), paint=['#0a0b0d', '#e8e8e6', '#6d7276', '#3a1216', '#1a2c28'], gl=[.74, .86, 1.0, 2.3]),
    dict(name='kei', f='smart', yaw=0, L=2.95, lod=(9000, 2300, 650), mats=dict(Compteur1=None, LimpiaParabrisas=B, Plaque_fortow1=None, interiorLuces=B, Logo_jaune1=(MATTE, '#d9b400', .3, -1), Plastoco_Espejos=GB, Vidrios=GL, Vitres_noir1=GL, Partie_noir1=B, Feux_rouge_stop1=(TAIL, '#ff1408', 1, -1), Carroceria=(PAINT, '#ffffff', .7, -1), Carroceria02=GB, Pneus1=TY, Jantes1=CH, Vitres_sun1=GL, MIcasDelanteras=None, Phare1=(HEAD, '#fff6e8', 1, -1), Espejo=CH, Feux_blanc1=(HEAD, '#fff6e8', 1, -1), Feux_orange1=(MATTE, '#c04a06', .5, -1), **{'Material.003': B, 'Material': B}), paint=['#c8b48a', '#e6e6e2', '#7fb0b8', '#a81c1c', '#22262a', '#d9b8b8'], gl=[.55, .74, .82, 1.44]),
    dict(name='mini', f='japanese-mini', yaw=0, L=3.4, lod=(9000, 2400, 650), mats={'': TX(TEXD, L_MINI, .22)}, paint=['#ffffff'], gl=[.52, .72, .62, 1.7]),
    dict(name='truck', f='truck-wip', yaw=180, L=6.2, lod=(8000, 2400, 650), mats=dict(Material_45=TX(TEXD, L_TRUCK, .3), RootNode=GL), paint=['#ffffff'], gl=[.86, .84, .78, 3.05]),
    dict(name='bus', f='isuzu', yaw=-90, L=9.6, lod=(3434, 1500, 600), mats={'': TX(TEXE, L_MISC, .4)}, paint=['#ffffff'], gl=[1.02, .78, .95, 4.8])]
hexl = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); s2l = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
BUSW = [(805, 377), (1582, 377), (874, 923), (1651, 923)]
def build(m):
    parts = []
    for P, N, uv, I, mat in load(m['f']):
        if m['name'] == 'bus': i_ = I.ravel(); P, N, uv, I = P[i_], N[i_], uv[i_], np.arange(len(i_)).reshape(-1, 3); t_ = uv.reshape(-1, 3, 2); uv = np.clip(t_ - np.floor(t_.mean(1, keepdims=True)), 0, 1).reshape(-1, 2) * [1, .5]  # its picture repeats: bring every face back to the first copy
        k = m['mats'].get(mat, m['mats'].get('', 0))
        if k == 0: print('  unmapped', mat); continue
        if k is None: continue
        if k == 'plate': k = (TEXE, '#ffffff', .2, L_MISC); X = P[:, 0]; uv = np.c_[(X - X.min()) / np.ptp(X), 1 - (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1])]; fr = P[:, 2].mean() < 0; uv[:, 0] = 1 - uv[:, 0] if fr else uv[:, 0]; uv = uv * [.139, .069] + [.0008, .922]  # model still nose to -z here
        if k == 'wheel': k = (TEXE, '#ffffff', .12, L_MISC); q = uv % 1.00001; rim = q[:, 1] > .38; c = (q - [.503, .678]) / .262 * .36; uv = np.where(rim[:, None], np.clip(c, -.48, .48) * [.25, .25] + [.375, .7891], [.262, .672])
        parts.append((P, N, uv, I, np.r_[k[0], hexl(k[1]), k[2], k[3]]))
    n = 0; Ps, Ns, Us, Is, Ks = [], [], [], [], []
    for P, N, uv, I, k in parts: Ps.append(P); Ns.append(N); Us.append(uv); Is.append(I + n); Ks.append(np.tile(k, (len(P), 1))); n += len(P)
    P, N, U, I, K = map(np.concatenate, (Ps, Ns, Us, Is, Ks)); a = math.radians(m['yaw']); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); P, N = P @ R.T, N @ R.T
    P -= [(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min(), (P[:, 2].min() + P[:, 2].max()) / 2]; P *= m['L'] / np.ptp(P[:, 2])
    if m['name'] == 'mini': P *= [.92, .92, 1]
    I = I[np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) > 1e-9]
    # keep only what can be seen from outside, above the road
    sc = rs.EmbreeScene(); TriangleMesh(sc, P[I].astype(np.float32)); seen = np.zeros(len(I), int); rg = np.random.default_rng(1); cen, ext = P.mean(0), np.linalg.norm(np.ptp(P, axis=0)) / 2
    for q in range(90):
        t, el = q * 2.39996, math.asin(-.12 + 1.1 * (q + .5) / 90); d = -np.array([math.cos(el) * math.cos(t), math.sin(el), math.cos(el) * math.sin(t)]); s = np.cross(d, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, d); g = rg.uniform(-ext, ext, (160000, 2)); o = P.min(0) / 2 + P.max(0) / 2 - d * 20 + g[:, :1] * s + g[:, 1:] * u
        h = sc.run(o.astype(np.float32), np.tile(d, (len(o), 1)).astype(np.float32)); h = h[h >= 0]; seen += np.bincount(h, minlength=len(I))
    I0 = len(I); I = I[seen > 0]
    # wheels: connected pieces that are round when seen from the side and stand on the ground
    key = np.unique(np.round(P * 400).astype(int), axis=0, return_inverse=True)[1].ravel(); nc, lab = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[key[I[:, 0]], key[I[:, 1]]], np.r_[key[I[:, 1]], key[I[:, 2]]])), shape=(key.max() + 1,) * 2), directed=False); lab = lab[key]; used = np.zeros(len(P), bool); used[I.ravel()] = 1
    lo = np.full((nc, 3), 9e9); hi = -lo; np.minimum.at(lo, lab[used], P[used]); np.maximum.at(hi, lab[used], P[used]); S = hi - lo; wh = []
    for c in np.argsort(-S[:, 1]):
        if lo[c, 1] < .06 and .42 < S[c, 1] < 1.1 and abs(S[c, 1] / max(S[c, 2], 1e-6) - 1) < .12 and S[c, 0] < .6: ce = (lo[c] + hi[c]) / 2; r = S[c, 1] / 2; any(np.hypot(*(ce[1:] - w[1:3])) < r and abs(ce[0] - w[0]) < .45 for w in wh) or wh.append((ce[0], ce[1], ce[2], r, lo[c, 0], hi[c, 0]))
    X = np.zeros((len(P), 3), int)
    for ce0, cy, cz, r, x0, x1 in wh: m_ = (np.hypot(hi[:, 1] - cy, hi[:, 2] - cz) < r * 1.5) & (np.hypot(lo[:, 1] - cy, lo[:, 2] - cz) < r * 1.5) & (lo[:, 0] > x0 - .12) & (hi[:, 0] < x1 + .12); X[m_[lab]] = [1, round(cy * 1000), round(cz * 1000)]
    lab_ = X[:, 0] + 2 * (X[:, 2] > 0) + 4 * (P[:, 0] > 0) * X[:, 0]
    print(m['name'], 'size', np.ptp(P, axis=0).round(2), 'tris', I0, '->', len(I), 'wheels', [tuple(np.round(w[:4], 2)) for w in wh])
    if m['name'] == 'truck':  # the model is untextured clay: dark tyres, grey hubs and chassis
        for ce0, cy, cz, r, x0, x1 in wh: d = np.hypot(P[:, 1] - cy, P[:, 2] - cz); w = (X[:, 0] == 1) & (d < r * 1.1); K[w, 1:4] = np.where((d[w] > r * .64)[:, None], .10, .62)
        lowp = (X[:, 0] == 0) & (P[:, 1] < .95) & (P[:, 2] < 1.6); K[lowp, 1:4] = .28
    ex = []
    if m['name'] == 'truck':  # the lorry's sign on both sides of the box, and plates
        zz = P[:, 2]; bx = P[P[:, 1] > 2.0]; xm = P[(P[:, 1] > 1.3) & (zz < -.2)][:, 0].max() + .012
        for s in (-1, 1): z0, z1 = (-2.45, .55) if s > 0 else (.55, -2.45); ex.append(([[s * xm, 1.15, z1], [s * xm, 1.15, z0], [s * xm, 2.45, z0], [s * xm, 2.45, z1]], [s, 0, 0], (.5, .664, .5, .25)))
    for q, n_, (u, v, w, h) in ex: k = len(P); q = np.array(q); fl = np.cross(q[1] - q[0], q[2] - q[0]) @ n_ < 0; P = np.r_[P, q]; N = np.r_[N, np.tile(np.array(n_, float), (4, 1))]; U = np.r_[U, [[u, v + h], [u + w, v + h], [u + w, v], [u, v]]]; K = np.r_[K, np.tile([TEXE, 1, 1, 1, .2, L_MISC], (4, 1))]; X = np.r_[X, np.zeros((4, 3), int)]; lab_ = np.r_[lab_, np.full(4, 9)]; I = np.r_[I, [[k, k + 2, k + 1], [k, k + 3, k + 2]] if fl else [[k, k + 1, k + 2], [k, k + 2, k + 3]]]
    # weld identical corners, then thin
    D = np.c_[np.round(P * 4000), np.round(N * 40), np.round(U * 2048) * (K[:, 5:] >= 0), np.round(K * 255), lab_].astype(int); _, first, inv = np.unique(D, axis=0, return_index=True, return_inverse=True); I = inv.ravel()[I]; P, N, U, K, X = P[first], N[first], U[first], K[first], X[first]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    f = str(TMP / m['name']); P.astype('<f4').tofile(f + '.p'); np.c_[N, U * (K[:, 5:] >= 0)].astype('<f4').tofile(f + '.a'); I.astype('<u4').tofile(f + '.i'); return P, N, U, K, X, dict(f=f, w=[.35, .35, .35, 1.2, 1.2], t=m['lod'], e=.5)
blob = bytearray()
def add(a):
    while len(blob) % 4: blob.append(0)
    p = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return p
def pack(P, N, U, K, X, I):
    v, I = np.unique(I, return_inverse=True); P, N, U, K, X = P[v], N[v], U[v], K[v], X[v]; n = len(P); s = 4000 if np.abs(P).max() < 8 else 2000; tx = K[:, 5] >= 0; U = np.where(tx[:, None], np.clip(U - np.floor(U) if (np.abs(U[tx]).max() if tx.any() else 0) > 1.02 else U, 0, 1), 0)
    return dict(n=n, i=len(I.ravel()), s=s, p=add(np.c_[np.round(P * s), K[:, 5]].astype('<i2')), m=add(np.c_[np.round(N * 127), K[:, 0]].astype('i1')), u=add(np.round(U * 65535).astype('<u2')), c=add(np.round(K[:, 1:5] * 255).astype('u1')), x=add(np.c_[X, np.zeros(n)].astype('<i2')), ix=add(I.ravel().astype('<u2')))
R = [build(m) for m in MODELS]; json.dump([r[5] for r in R], open(TMP / 'job.json', 'w')); print(subprocess.run(['node', 'tools/simp.mjs', str(TMP / 'job.json')], capture_output=True, text=True).stdout)
cars = [dict(name=m['name'], len=m['L'], w=round(float(np.ptp(P[:, 0])), 2), h=round(float(P[:, 1].max()), 2), gl=m['gl'], paint=[s2l(hexl(c)).round(4).tolist() for c in m['paint']], lod=[pack(P, N, U, K, X, np.fromfile(j['f'] + f'.o{k}', '<u4').reshape(-1, 3)) for k in range(3)]) for m, (P, N, U, K, X, j) in zip(MODELS, R)]
# ---- one commuter carriage, 20 m along z, floor of the wheels at 0
V, Q = [], []
def face(pts, ns, uvs, k=TEXE, c=(1, 1, 1), g=.35, l=L_MISC): b = len(V); [V.append([*p, *n, *u, k, *c, g, l]) for p, n, u in zip(pts, ns, uvs)]; Q.extend([[b, b + 1, b + 2], [b, b + 2, b + 3]])
def bx(x0, x1, y0, y1, z0, z1, c=.03, g=.05):
    for ax, s in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)):
        n = np.zeros(3); n[ax] = s; a, b = [i for i in range(3) if i != ax]; lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); p = np.tile(lo if s < 0 else hi, (4, 1)).astype(float); p[[1, 2], a] = hi[a]; p[[0, 3], a] = lo[a]; p[[2, 3], b] = hi[b]; p[[0, 1], b] = lo[b]; w = np.cross(p[1] - p[0], p[2] - p[0]) @ n; p = p if w > 0 else p[::-1]; face(p, [n] * 4, [[0, 0]] * 4, MATTE, (c,) * 3, g, -1)
for s in (-1, 1):
    for a, b in zip(np.linspace(-9.9, 9.9, 5), np.linspace(-9.9, 9.9, 5)[1:]): z = (a, b) if s < 0 else (b, a); u = [(9.9 + s * q) / 19.8 if s < 0 else (9.9 - q) / 19.8 for q in z]; face([[s * 1.45, 1.05, z[0]], [s * 1.45, 1.05, z[1]], [s * 1.45, 3.55, z[1]], [s * 1.45, 3.55, z[0]]], [[s, 0, 0]] * 4, [[u[0], .656], [u[1], .656], [u[1], .5005], [u[0], .5005]])
    e = 9.92 * s; x = (-1.45, 1.45) if s > 0 else (1.45, -1.45); face([[x[0], 1.05, e], [x[1], 1.05, e], [x[1], 3.75, e], [x[0], 3.75, e]], [[0, 0, s]] * 4, [[.002, .913], [.248, .913], [.248, .666], [.002, .666]])
t = np.linspace(0, math.pi, 13); arc = np.c_[1.45 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .5, 3.55 + .42 * np.sin(t) ** .7]; an = np.c_[np.cos(t) * .6, np.sin(t) + .1]; an /= np.linalg.norm(an, axis=1, keepdims=True)
for i in range(12): face([[*arc[i], 9.9], [*arc[i], -9.9], [*arc[i + 1], -9.9], [*arc[i + 1], 9.9]], [[*an[i], 0], [*an[i], 0], [*an[i + 1], 0], [*an[i + 1], 0]], [[0, 0]] * 4, MATTE, (.30, .32, .34), .4, -1)
bx(-1.25, 1.25, .55, 1.05, -5.6, 5.6); [bx(-.95, .95, 3.9, 4.18, z - 1.5, z + 1.5, .35, .2) for z in (-5.5, 5.5)]; [bx(-1.3, 1.3, .25, .8, z - 1.6, z + 1.6, .02) for z in (-7, 7)]
V, Q = np.array(V, float), np.array(Q); train = pack(V[:, :3], V[:, 3:6], V[:, 6:8], np.c_[V[:, 8:14]], np.zeros((len(V), 3), int), Q)
while len(blob) % 4: blob.append(0)
open('site/data/actors.bin', 'wb').write(blob); json.dump(dict(cars=cars, train=train, tex=4), open('site/data/actors.json', 'w'), separators=(',', ':')); print('actors %.2f MB' % (len(blob) / 1e6), [[l['i'] // 3 for l in c['lod']] for c in cars], 'train', train['i'] // 3)
# ---- textures: alpha = paint mask (taxi) or glow mask (our own liveries)
def rgb(p): return np.asarray(Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255.
def put(i, a, al): Image.fromarray((np.dstack([a, al]).clip(0, 1) * 255).round().astype(np.uint8), 'RGBA').save(f'site/tex/p{i}.webp', quality=86, method=6, exact=True)
t = rgb(next(A.glob('carbon*')) / 'tex0.png'); sat = (t.max(-1) - t.min(-1)) / (t.max(-1) + 1e-3); mk = np.clip((sat - .45) / .3, 0, 1) * (t[..., 0] > t[..., 2] * 1.6) * (t[..., 1] > t[..., 0] * .4) * np.clip(t[..., 0] * 3 - .5, 0, 1); t2 = np.where(mk[..., None] > 0, t * (1 - mk[..., None]) + mk[..., None] * (t[..., :1] / .93), t); put(L_TAXI, t2, .02 + .98 * mk)
put(L_MINI, rgb(next(A.glob('japanese-mini*')) / 'tex0.png') ** 1.1 * .92, np.ones((1024, 1024)))
t = rgb(next(A.glob('truck-wip*')) / 'tex0.png'); put(L_TRUCK, t * [.90, .91, .92] + .015, np.ones((1024, 1024)))
put(L_MISC, rgb('out/veh0.png'), .02 + .98 * rgb('out/veh1.png')[..., 0])
