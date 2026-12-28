"""Ray-traced lighting baked into vertices, the ground light map and the crowd's light probes, then packed for the web."""
import sys, time, json, os; sys.path.insert(0, 'tools')
import numpy as np, math
from multiprocessing import Pool
t0 = time.time(); log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)
FAST = '--fast' in sys.argv; RE = '--repack' in sys.argv  # repack = reuse the last ray-traced light
import city
from geo import *
from PIL import Image
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
if os.path.exists('out/back.npy') and '--raw' not in sys.argv:  # surfaces the wall checker saw from behind get a second side
    BK = set(map(tuple, np.load('out/back.npy').tolist())); key = lambda P, N, f: np.c_[np.round(P[f].mean(1) * 20), np.round(N[f[:, 0]] * 4)].astype(int); nb = 0
    for g in ('static', 'detail', 'win'):
        P, N, UV, C, E, L, I = G[g].cat(); f = I.reshape(-1, 3); m = np.fromiter((tuple(k) in BK for k in key(P, N, f).tolist()), bool, len(f)); f = f[m]; nb += len(f)
        if len(f): i = f[:, ::-1].ravel(); G['static' if g == 'win' else g].add(P[i], -N[i], UV[i] * (g != 'win') + .5 * (g == 'win'), C[i] if g != 'win' else C[i] * 0 + .3, E[i] * 0, L[i] * (g != 'win'), np.arange(len(i)))
    print('second sides', nb)
sP, sN, sUV, sC, sE, sL, sI = G['static'].cat(); dP, dN, dUV, dC, dE, dL, dI = G['detail'].cat(); gP, gN, gUV, gC, gE, gL, gI = G['ground'].cat(); wP, wN, wUV, wC, wE, wL, wI = G['win'].cat(); lP, lN, lUV, lC, lE, lL, lI = G['leaf'].cat() if G['leaf'].P else (np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0), np.zeros(0, int))
SKY = np.array([.020, .024, .046]) * 1.2
o1, o2, o3, o4 = np.cumsum([len(sP), len(dP), len(gP), len(wP)]); AP = np.concatenate([sP, dP, gP, wP, lP]); AN = np.concatenate([sN, dN, gN, wN, lN]); AC = np.concatenate([sC, dC, gC, wC * 0, lC]); AE = np.concatenate([sE, dE, gE, wE * .3, lE]); AI = np.concatenate([sI, dI + o1, gI + o2, wI + o3]).reshape(-1, 3)  # leaves catch light but cast no shadow
log('verts', len(AP), 'tris', len(AI), 'static', len(sI) // 3, 'detail', len(dI) // 3)
scene = rs.EmbreeScene(); TriangleMesh(scene, AP[AI].astype(np.float32))
# ---- lights: split big panels into patches
Lp, Ln, Lw, Lr = [], [], [], []   # position, normal (0 = omni), power, near-radius
for O, U, V, n, E in rects:
    lu, lv = np.linalg.norm(U), np.linalg.norm(V); s = .9 if O[1] < 6 else 2.4; a, b = max(1, round(lu / s)), max(1, round(lv / s)); w = E * lu * lv / (a * b)
    if w.max() < .004: continue
    for i in range(a):
        for j in range(b): Lp.append(O + U * (i + .5) / a + V * (j + .5) / b + n * .03); Ln.append(n); Lw.append(w); Lr.append(math.sqrt(lu * lv / (a * b) / math.pi))
for p, w, r in points: Lp.append(p); Ln.append([0, 0, 0]); Lw.append(w); Lr.append(r)
Lp, Ln, Lw, Lr = map(np.array, (Lp, Ln, Lw, Lr)); log('light patches', len(Lp))
def occluded(o, d, dist): return scene.run(o.astype(np.float32), d.astype(np.float32), dist.astype(np.float32), query='OCCLUDED')
def hemi(n):  # cosine directions, same set for every point so the result is smooth
    i = np.arange(n); u = (i + .5) / n; phi = i * 2.399963; r = np.sqrt(u); return np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], 1)
def basis(n): s = np.where(n[:, 2:] >= 0, 1., -1.); a = -1 / (s + n[:, 2:]); b = n[:, :1] * n[:, 1:2] * a; return np.concatenate([1 + s * n[:, :1] ** 2 * a, s * b, -s * n[:, :1]], 1), np.concatenate([b, s + n[:, 1:2] ** 2 * a, -n[:, 1:2]], 1)
EPS = .0045 if FAST else .002
def direct(args):
    lights, P, N, wrap = args; tree = cKDTree(P); out = np.zeros((len(P), 6)); bo, bd, bt, bi, bw = [], [], [], [], []; cnt = 0
    def flush():
        nonlocal bo, bd, bt, bi, bw, cnt
        if not bo: return
        h = occluded(np.concatenate(bo), np.concatenate(bd), np.concatenate(bt)); i = np.concatenate(bi); w = np.concatenate(bw); ok = np.asarray(h) != 0 if HIT0 else np.asarray(h) == 0
        dd = np.concatenate(bd)[ok] * w[ok].mean(1, keepdims=True); i = i[ok]; w = w[ok]
        for c in range(3): out[:, c] += np.bincount(i, w[:, c], len(P)); out[:, 3 + c] += np.bincount(i, dd[:, c], len(P))
        bo, bd, bt, bi, bw, cnt = [], [], [], [], [], 0
    for l in lights:
        w = Lw[l]; R = math.sqrt(w.max() / EPS); idx = np.array(tree.query_ball_point(Lp[l], min(R, 60)), int)
        if not len(idx): continue
        d = Lp[l] - P[idx]; r2 = (d * d).sum(1); r = np.sqrt(r2); d /= np.maximum(r, 1e-6)[:, None]; cs = (d * N[idx]).sum(1); cs = np.maximum((cs + wrap) / (1 + wrap), 0)
        cl = np.maximum(-(d @ Ln[l]), 0) if Ln[l].any() else 1.; e = cs * cl / (r2 + Lr[l] ** 2); k = e * w.max() > EPS
        if not k.any(): continue
        idx, e, dd, r = idx[k], e[k], d[k], r[k]; near = Lr[l] + .02 if not Ln[l].any() else .06
        bo.append(P[idx] + N[idx] * .015 + dd * .01); bd.append(dd); bt.append(np.maximum(r - near - .02, .001)); bi.append(idx); bw.append(e[:, None] * w); cnt += len(idx)
        if cnt > 400000: flush()
    flush(); return out
# which value means "nothing in the way"?
t = occluded(np.array([[0, 500., 0], [0, 3., 0]]), np.array([[0, 1., 0], [0, -1., 0]]), np.array([100., 100.])); HIT0 = False; FREE = np.asarray(t)[0]; HITV = np.asarray(t)[1]; log('occlusion codes free/hit', FREE, HITV); HIT0 = bool(FREE != 0)
def lift(a, k=1.7): l = a.max(-1, keepdims=True); return a * (1 + k / (1 + l * 2.6)) + np.array([.030, .028, .046]) * .55  # eyes adapted to the dark
def run_direct(P, N, wrap=0.):
    k = 4; ch = [(list(range(i, len(Lp), 16)), P, N, wrap) for i in range(16)]
    with Pool(k) as pool: return sum(pool.imap_unordered(direct, ch))
def indirect(args):
    P, N, Bt, n = args; H = hemi(n); t, b = basis(N); out = np.zeros((len(P), 6))
    for h in H:
        d = t * h[0] + b * h[1] + N * h[2]; hit = np.asarray(scene.run((P + N * .02).astype(np.float32), d.astype(np.float32))); m = hit < 0; L = np.zeros((len(P), 3)); L[m] = SKY * (.35 + .65 * np.clip(d[m, 1:2] * 2 + .3, 0, 1)); L[~m] = Bt[hit[~m]]; out[:, :3] += L; out[:, 3:] += d * L.mean(1, keepdims=True)
    return out * math.pi / n
def run_indirect(P, N, Bt, n):
    c = np.array_split(np.arange(len(P)), 32)
    with Pool(4) as pool: return np.concatenate(pool.map(indirect, [(P[i], N[i], Bt, n) for i in c]))
if RE: Z = np.load('out/raw.npz'); assert len(Z['IRR']) == len(AP); run_direct = lambda P, N, wrap=0.: np.zeros((len(P), 6)); run_indirect = lambda P, N, B, n: np.zeros((len(P), 6))
D = run_direct(AP, AN, .0); log('direct done', D.mean(0))
rough = np.where(True, .8, 1)  # average texture brightness
B = AC * D[:, :3] / math.pi * .75 + AE * .0; Bt = B[AI].mean(1); n1 = 24 if FAST else 64
I1 = run_indirect(AP, AN, Bt, 12 if FAST else 24); log('bounce 1', I1.mean(0)); B2 = AC * (D + I1)[:, :3] / math.pi * .75; Bt2 = B2[AI].mean(1)
I2 = run_indirect(AP, AN, Bt2, n1); log('bounce 2', I2.mean(0)); IRR = D + I2; DIR = IRR[:, 3:] / np.maximum(IRR[:, :3].mean(1, keepdims=True), 1e-6); IRR = IRR[:, :3]
# ---- ground light map
GX0, GX1, GZ0, GZ1 = -90, 90, -90, 46; PX = 2 if FAST else 5; w, h = (GX1 - GX0) * PX, (GZ1 - GZ0) * PX
xs, zs = np.meshgrid(GX0 + (np.arange(w) + .5) / PX, GZ0 + (np.arange(h) + .5) / PX); GPp = np.stack([xs.ravel(), np.full(w * h, .012), zs.ravel()], 1); 
road = (np.abs(GPp[:, 2]) < 7.95) | ((np.abs(GPp[:, 0]) < 6.95) & (GPp[:, 2] < -8)); GPp[road, 1] = -.085; GPn = np.tile([0, 1., 0], (len(GPp), 1))
LM = run_direct(GPp, GPn) + run_indirect(GPp, GPn, Bt2, 24 if FAST else 48); LM = LM[:, :3]; log('ground map', LM.mean(0)); LM = LM.reshape(h, w, 3)
if RE: IRR, LM, DIR = Z['IRR'], Z['LM'], Z['DIR']
LM0 = LM
for _ in range(1):  # light blur hides sampling noise
    k = np.pad(LM, ((1, 1), (1, 1), (0, 0)), 'edge'); LM = (k[1:-1, 1:-1] * 4 + k[:-2, 1:-1] * 2 + k[2:, 1:-1] * 2 + k[1:-1, :-2] * 2 + k[1:-1, 2:] * 2 + k[:-2, :-2] + k[2:, 2:] + k[:-2, 2:] + k[2:, :-2]) / 16
LM = lift(LM); LMAX = 6.; enc = lambda a, m: (np.clip(np.sqrt(np.clip(a / m, 0, 1)) * 255 + np.random.default_rng(1).random(a.shape) - .5, 0, 255)).round().astype(np.uint8)
os.makedirs('site/data', exist_ok=True); Image.fromarray(enc(LM / math.pi, LMAX / math.pi)).save('site/data/ground.png', optimize=True)
# ---- probes for people and cars (average light arriving from the sides and above)
def probe(P):
    o = 0; dirs = [(1, .3, 0), (-1, .3, 0), (0, .3, 1), (0, .3, -1), (0, 1, 0)]
    for d in dirs: d = np.array(d, float); d /= np.linalg.norm(d); N = np.tile(d, (len(P), 1)); o = o + run_direct(P, N, .3) + run_indirect(P, N, Bt2, 12)
    return o[:, :3] / len(dirs)
w2, h2 = GX1 - GX0, GZ1 - GZ0; xs, zs = np.meshgrid(GX0 + np.arange(w2) + .5, GZ0 + np.arange(h2) + .5); PR = probe(np.stack([xs.ravel(), np.full(w2 * h2, 1.25), zs.ravel()], 1)).reshape(h2, w2, 3)
PR, NP_ = (Z['PR'], Z['NP']) if RE else (PR, probe(np.array([n[1] + [0, 1.15, 0] for n in npcs])))
if not RE: np.savez('out/raw.npz', DIR=DIR.astype(np.float32), IRR=IRR.astype(np.float32), LM=LM0.astype(np.float32), PR=PR, NP=NP_)
PR = lift(PR, 2.2); NP_ = lift(NP_, 1.) / math.pi; IRR = lift(IRR)
Image.fromarray(enc(PR / math.pi, LMAX / math.pi)).save('site/data/probe.png', optimize=True); log('probes')
# ---- roof height map: keeps rain out from under cover
o = np.stack([xs.ravel(), np.full(w2 * h2, 90.), zs.ravel()], 1); q = scene.run(o.astype(np.float32), np.tile([0, -1., 0], (len(o), 1)).astype(np.float32), query='DISTANCE'); RH = np.clip(90 - np.asarray(q), 0, 60); Image.fromarray((RH / 60 * 255).round().astype(np.uint8).reshape(h2, w2)).save('site/data/roof.png')
# ---- pack: 20 bytes a vertex, split into 32 m chunks
half = lambda a: np.clip(a, 0, 60).astype(np.float16)
blob, chunks = bytearray(), []
tri_chunk = []
s8 = lambda a, w=0.: np.round(np.c_[np.clip(a, -1, 1), np.broadcast_to(w, len(a))] * 127).astype(np.int8)
def pack(P, UV, C, L, I, kind, cell=16., N=None, Dr=None, al=None):
    tri = I.reshape(-1, 3); c = P[tri].mean(1); key = np.floor(c[:, [0, 2]] / cell).astype(int); far = np.maximum(np.abs(c[:, 0]) - 86, np.maximum(-c[:, 2] - 100, c[:, 2] - 64)) > 0; key[far] = (np.sign(c[far][:, [0, 2]] + [0, 25]) * 90).astype(int)
    key = np.c_[key, np.where(far, 0, np.where(c[:, 1] < -.13, -1, np.where((c[:, 1] > 3.5) & (c[:, 1] < 6.4) & (kind not in ('static', 'win', 'leaf')), 1, 0)))]
    u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); tri_chunk.append(inv + len(chunks))
    for j in range(len(u)):
        f = tri[inv == j]; ids, f2 = np.unique(f, return_inverse=True); p = P[ids]; o = np.floor((p.min(0) + p.max(0)) / 2); sc = max(np.abs(p - o).max() / 32000, 1 / 512); q = np.round((p - o) / sc).astype(np.int16); uv = np.round(np.clip(UV[ids] * 1024 * 4, -32767, 32767)).astype(np.int16) if np.abs(UV[ids]).max() < 7.9 else None
        us = 4096
        if uv is None: m = np.abs(UV[ids]).max(); us = 32000 / m; uv = np.round(UV[ids] * us).astype(np.int16)
        while len(blob) % 4: blob.append(0)
        n = len(ids); a = len(blob); blob.extend(np.c_[q, L[ids].astype(np.int16)].astype('<i2').tobytes()); b = len(blob); blob.extend(uv.astype('<i2').tobytes()); d = len(blob); blob.extend(np.c_[half(C[ids]), ((np.abs(P[ids, 1:2] - np.array([[0, -.1, -.105, -.12]])).min(1) > .002) if al is None else al[ids]).astype(np.float16)].astype('<f2').tobytes()); nr = len(blob); (blob.extend(np.c_[s8(N[ids]), s8(Dr[ids] if Dr is not None else N[ids] * 0)].tobytes()) if N is not None else None); e = len(blob); big = n > 65535; blob.extend(f2.astype('<u4' if big else '<u2').tobytes())
        chunks.append(dict(k=kind, nr=nr, n=n, i=int(f2.size), big=int(big), pos=a, uv=b, col=d, idx=e, o=o.tolist(), s=sc, us=us, r=float(np.linalg.norm(p - (p.min(0) + p.max(0)) / 2, axis=1).max()), c=((p.min(0) + p.max(0)) / 2).round(2).tolist()))
col_ = AC * IRR / math.pi + AE; cut = lambda a, i: a[[0, o1, o2, o3, o4][i]:[o1, o2, o3, o4, len(AP)][i]]
pack(sP, sUV, cut(col_, 0), sL, sI, 'static', N=sN, Dr=cut(DIR, 0)); pack(dP, dUV, cut(col_, 1), dL, dI, 'detail', 16., N=dN, Dr=cut(DIR, 1)); pack(gP, gUV, gC, gL, gI, 'ground', 1000.); pack(wP, wUV, wE, wL, wI, 'win', 24., N=wN, al=wC[:, 0]); nvis = len(chunks)
if len(lP): pack(lP, lUV, cut(col_, 4), lL, lI, 'leaf', 24., N=lN)
hP, hN, hUV, hC, hE, hL, hI = G['glass'].cat(); pack(hP, hUV, hC, hL, hI, 'glass', 40.)
# ---- mirrored bright panels for wet-ground reflections (quad with soft edges) and dark building masses
mq = []; seen = 0
for O, U, V, E, item, flip, crop in mirror:
    lu, lv = np.linalg.norm(U), np.linalg.norm(V)
    if max(E) * lu * lv < .10 or abs(O[0]) > 100: continue
    if item: it = ITEM[item]; x, y, ww, hh = it['x'], it['y'], it['w'], it['h']; x, y, ww, hh = (x + ww * crop[0], y + hh * crop[1], ww * (crop[2] - crop[0]), hh * (crop[3] - crop[1])) if crop else (x, y, ww, hh); r = (x, y, ww, hh, it['l'])
    else: r = (.4, .4, .1, .1, 0)
    mq.append([*O, *U, *V, *E, *r, 1 if flip else 0])
np.array(mq, '<f4').tofile('site/data/mirror.bin')
sP2, _, sUV2, _, _, sL2, sI2 = G['screen'].cat()
rn = lambda a, k=3: [round(float(x), k) for x in a]
meta = dict(gmap=[GX0, GZ0, GX1 - GX0, GZ1 - GZ0], lmax=LMAX / math.pi, chunks=chunks, mirror=len(mq), occl=[rn(o) for o in occl], glows=[rn(g) for g in glows], cols=[rn(c) for c in cols], floors=[rn(f) for f in floors], holes=holes, sigs=[rn(s) for s in sigs], beacons=[rn(s) for s in beacons], seats=[rn(s) for s in seats], sounds=[[s[0], *rn(s[1:])] for s in sounds], npcs=[[n[0], *rn(n[1]), round(n[2], 3), n[3], *rn(l, 4)] for n, l in zip(npcs, NP_)], screen=dict(p=rn(sP2.ravel()), uv=rn(sUV2.ravel()), l=[int(x) for x in sL2], i=[int(x) for x in sI2]), led=[ITEM[f'led{i}'] for i in range(4)], glow=ITEM['glow'], layers=TEX['layers'], nm=MAT['room0'])
np.savez('out/vis.npz', N=AN.astype(np.float32), P=AP.astype(np.float32), I=AI.astype(np.int32), T=np.concatenate(tri_chunk[:4]).astype(np.int32), n=nvis)
json.dump(meta, open('site/data/city.json', 'w'), separators=(',', ':')); __import__('gzip').open('site/data/city.bin', 'wb', 9 if not FAST else 1).write(blob); log('packed', len(blob) / 1e6, 'MB', len(chunks), 'chunks; mirror', len(mq), 'models used', len(used)); json.dump(sorted(used), open('out/used.json', 'w'))
