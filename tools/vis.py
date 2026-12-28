"""For every 4 m patch you can stand on, record which chunks of the city can be seen from it, so the rest is never drawn."""
import numpy as np, json, math, base64; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from multiprocessing import Pool
Z = np.load('out/vis.npz'); P, I, TC, n = Z['P'], Z['I'], Z['T'], int(Z['n']); scene = rs.EmbreeScene(); TriangleMesh(scene, P[I]); R = np.fromfile('out/reach.bin', '<f4').reshape(-1, 3); k = np.c_[np.floor(R[:, 0] / 4), np.round(R[:, 1] / 1.7), np.floor(R[:, 2] / 4)].astype(int); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel()
m = 9000; i = np.arange(m) + .5; y = 1 - 2 * i / m; y = np.sign(y) * np.abs(y) ** 1.35; r = np.sqrt(1 - y * y); DIR = np.stack([r * np.cos(i * 2.399963), y, r * np.sin(i * 2.399963)], 1).astype(np.float32)
def one(j):
    pts = R[inv == j]; rg = np.random.default_rng(j); pts = pts[rg.choice(len(pts), min(7, len(pts)), False)]; o = np.zeros(n, bool)
    for a, p in enumerate(pts):
        for h in ((1.65,) if a % 3 else (1.65, 1.1)): t = np.asarray(scene.run(np.tile(p + [0, h, 0], (m, 1)).astype(np.float32), DIR)); o[np.unique(TC[t[t >= 0]])] = True
    return o
if __name__ == '__main__':
    with Pool(4) as q: S = np.array(q.map(one, range(len(u)), 16))
    at = {tuple(x): i for i, x in enumerate(u)}; V = {}
    for x, i in at.items():
        o = S[i].copy()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    g = at.get((x[0] + a, x[1] + b, x[2] + c)); 
                    if g is not None: o |= S[g]
        V[f'{x[0]},{x[1]},{x[2]}'] = base64.b64encode(np.packbits(o, bitorder='little').tobytes()).decode()
    json.dump(V, open('site/data/seen.json', 'w'), separators=(',', ':')); print('cells', len(V), 'chunks', n, 'seen on average', S.sum(1).mean().round(1))
