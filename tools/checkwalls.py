"""Find walls you can see through (surfaces seen from behind) and places where something invisible stops you."""
import numpy as np, json, math; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from multiprocessing import Pool
Z = np.load('out/vis.npz'); P, I = Z['P'], Z['I'].reshape(-1, 3); T = P[I]; FN = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); AR = np.linalg.norm(FN, axis=1) / 2; FN /= np.maximum(AR[:, None] * 2, 1e-9)
VN = Z['N'][I].mean(1) if 'N' in Z.files else None
_v = (np.round(P * 500).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40])); _k = np.sort(_v[I], 1); _, _g = np.unique(_k, axis=0, return_inverse=True); _g = _g.ravel(); _f = FN @ np.array([.71, .37, .59]) > 0; _s = np.zeros((_g.max() + 1, 2), bool); _s[_g, _f.astype(int)] = 1; TWO = _s.all(1)[_g]  # same triangle present facing both ways
scene = rs.EmbreeScene(); TriangleMesh(scene, P[I]); R = np.fromfile('out/reach.bin', '<f4').reshape(-1, 3)
rg = np.random.default_rng(3); S = R[rg.permutation(len(R))[:9000]]; m = 700; i = np.arange(m) + .5; y = 1 - 2 * i / m; y = np.sign(y) * np.abs(y) ** 1.25; r = np.sqrt(1 - y * y); DIR = np.stack([r * np.cos(i * 2.399963), y, r * np.sin(i * 2.399963)], 1).astype(np.float32)
def back(s):
    o = []
    for p in s:
        a = rg.random() * 6.28; c, n = math.cos(a), math.sin(a); d = np.stack([DIR[:, 0] * c + DIR[:, 2] * n, DIR[:, 1], -DIR[:, 0] * n + DIR[:, 2] * c], 1); org = np.tile(p + [0, 1.6, 0], (m, 1)).astype(np.float32); t = np.asarray(scene.run(org, d.astype(np.float32))); dist = np.asarray(scene.run(org, d.astype(np.float32), query='DISTANCE')); h = t >= 0; b = h & (np.einsum('ij,ij->i', FN[np.maximum(t, 0)], d) > .02) & (dist < 60) & ~TWO[np.maximum(t, 0)]; g = org + d * np.where(d[:, 1:2] < -1e-3, (-.1 - org[:, 1:2]) / np.minimum(d[:, 1:2], -1e-3), 9e9); void = ~h & (np.abs(g[:, [0, 2]]).max(1) < 125)
        o.append((np.c_[org[b] + d[b] * dist[b, None], t[b], dist[b]], np.tile(p, (b.sum(), 1)), np.c_[org[void], d[void]]))
    return [np.concatenate(x) for x in zip(*o)]
if __name__ == '__main__':
    with Pool(4) as q: W = q.map(back, np.array_split(S, 32))
    H, F, V = [np.concatenate(x) for x in zip(*W)]; tot = len(S) * m
    print(f'rays {tot}, surfaces seen from behind {len(H)} ({100 * len(H) / tot:.3f}%), looking down into nothing {len(V)}')
    if '--save' in __import__('sys').argv: j = np.unique(H[:, 3].astype(int)); f = I[j]; new = np.c_[np.round(P[f].mean(1) * 20), np.round(Z['N'][f[:, 0]] * 4)].astype(int); old = np.load('out/back.npy') if __import__('os').path.exists('out/back.npy') else new[:0]; np.save('out/back.npy', np.unique(np.r_[old, new], axis=0)); print('saved', len(new), 'surfaces that need a second side')
    k = np.c_[np.round(H[:, :3] / 2).astype(int), np.round(FN[H[:, 3].astype(int)]).astype(int)]; u, inv, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); od = np.argsort(-n)
    for j in od[:14]: q = H[inv == j]; f = F[inv == j]; a = np.median(q[:, :3], 0).round(1); print(n[j], 'at', a.tolist(), 'normal', u[j][3:].tolist(), 'from', f[0].round(1).tolist(), 'dist', q[:, 4].mean().round(1))
    if len(V): kv = np.unique(np.round(V[:, :3] / 4).astype(int), axis=0, return_counts=True); o = np.argsort(-kv[1])[:12]; print('void from', [(kv[0][j] * 4).tolist() + [int(kv[1][j])] for j in o])
