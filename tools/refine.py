"""Rounds off faceted models: curved areas get extra triangles that follow the curve, flat faces and hard edges stay as they are."""
import numpy as np, os, hashlib, pathlib
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def _topo(V, F, thr):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(n, axis=1); n /= np.maximum(ar, 1e-15)[:, None]; m = len(F)
    he = np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2); s = np.sort(he, 1); E, inv, cnt = np.unique(s, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); o = np.argsort(inv, kind='stable'); st = np.r_[0, np.cumsum(cnt)[:-1]]; two = cnt == 2
    h0, h1 = o[st], o[np.minimum(st + 1, len(o) - 1)]; f0, f1 = h0 // 3, h1 // 3; opp = he[h0, 0] == he[h1, 1]; cos = np.sum(n[f0] * n[f1], 1); smooth = two & opp & (cos > np.cos(np.radians(thr)))
    # corners joined across smooth edges share one normal
    e = np.where(smooth)[0]; a0, b0 = h0[e], f0[e] * 3 + (h0[e] % 3 + 1) % 3; a1, b1 = h1[e], f1[e] * 3 + (h1[e] % 3 + 1) % 3; r, c = np.r_[a0, b0], np.r_[b1, a1]; lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(3 * m, 3 * m)), directed=False)[1]
    p = V[F]; u = np.roll(p, -1, 1) - p; w = np.roll(p, 1, 1) - p; ang = np.arccos(np.clip(np.sum(u * w, -1) / np.maximum(np.linalg.norm(u, axis=-1) * np.linalg.norm(w, axis=-1), 1e-15), -1, 1)); N = np.zeros((lab.max() + 1, 3)); wt = (ang * ar[:, None]).ravel(); np.add.at(N, lab, np.repeat(n, 3, 0) * wt[:, None]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return E, inv.reshape(m, 3), smooth, h0, h1, N[lab].reshape(m, 3, 3), two
def refine(P, I, thr=62, levels=2, eps=.0015, maxd=.12):
    """-> V, F, corner normals, source face of every triangle"""
    k = np.round(P * 5e3).astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); V = P[first].astype(float); F = inv.ravel()[np.asarray(I).reshape(-1, 3)]; src = np.arange(len(F)); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, src = F[ok], src[ok]
    for lv in range(levels):
        E, fe, smooth, h0, h1, CN, two = _topo(V, F, thr); a, b = V[E[:, 0]], V[E[:, 1]]; d = b - a; L = np.linalg.norm(d, axis=1); mid = (a + b) / 2; new = mid.copy(); CNf = CN.reshape(-1, 3); f = h0 // 3; ha, hb = h0, f * 3 + (h0 % 3 + 1) % 3; sw = F.ravel()[h0] != E[:, 0]; na, nb = CNf[np.where(sw, hb, ha)], CNf[np.where(sw, ha, hb)]
        cor = -(np.sum(d * na, 1)[:, None] * na - np.sum(d * nb, 1)[:, None] * nb) / 8; new[smooth] += cor[smooth]
        cr = np.where(~smooth)[0]; nb_ = {}
        for e in cr: nb_.setdefault(E[e, 0], []).append(E[e, 1]); nb_.setdefault(E[e, 1], []).append(E[e, 0])
        for e in cr:
            i, j = E[e]; c = np.zeros(3)
            for x, y in ((i, j), (j, i)):
                q = nb_[x]
                if len(q) != 2: continue
                z = q[0] if q[1] == y else q[1]; u, w = V[y] - V[x], V[z] - V[x]; lu, lw = np.linalg.norm(u), np.linalg.norm(w)
                if lw < 1e-9 or lu < 1e-9 or -(u @ w) / (lu * lw) < np.cos(np.radians(thr)): continue
                c -= (u + w * min(1, lu / lw)) / 16
            new[e] += c
        dis = np.linalg.norm(new - mid, axis=1); big = dis > maxd * L; new[big] = mid[big] + (new - mid)[big] * (maxd * L[big] / dis[big])[:, None]; sp = (dis > eps) & (L > eps * 6)
        if not sp.any(): break
        ix = np.full(len(E), -1); ix[sp] = len(V) + np.arange(sp.sum()); V = np.r_[V, new[sp]]; nF, nS = [], []
        for t in range(len(F)):
            v = F[t]; m = ix[fe[t]]; g = m >= 0; c = g.sum()
            if c == 0: r = [v]
            elif c == 3: r = [(v[0], m[0], m[2]), (m[0], v[1], m[1]), (m[2], m[1], v[2]), (m[0], m[1], m[2])]
            else:
                s = int(np.argmax(g)) if c == 1 else (int(np.argmin(g)) + 1) % 3; v = np.roll(v, -s); m = np.roll(m, -s)
                r = [(v[0], m[0], v[2]), (m[0], v[1], v[2])] if c == 1 else [(m[0], v[1], m[1]), (v[0], m[0], m[1]), (v[0], m[1], v[2])]
            nF += r; nS += [src[t]] * len(r)
        F, src = np.array(nF), np.array(nS); ok = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-10; F, src = F[ok], src[ok]
    return V, F, _topo(V, F, thr)[5], src
DIR = pathlib.Path('out/smooth')
def smooth_part(name, k, P, N, C, E, I, thr, levels, eps):
    """Cached: a model part in, the rounded part out (same tuple layout)."""
    DIR.mkdir(exist_ok=True); h = hashlib.md5(b'4' + P.tobytes() + C.tobytes() + np.asarray(I).tobytes() + repr((thr, levels, eps)).encode()).hexdigest()[:12]; f = DIR / f'{name}_{k}_{h}.npz'
    if f.exists(): z = np.load(f); return z['P'], z['N'], z['C'], z['E'], z['I']
    V, F, CN, src = refine(P, I, thr, levels, eps); c0 = np.asarray(I).reshape(-1, 3)[src, 0]; A = np.c_[V[F].reshape(-1, 3), CN.reshape(-1, 3), np.repeat(C[c0], 3, 0), np.repeat(E[c0], 3, 0)]; _, first, inv = np.unique(np.round(A * [2e4] * 3 + [0] * 0 if False else np.c_[A[:, :3] * 2e4, A[:, 3:6] * 60, A[:, 6:] * 999]).astype(np.int64), axis=0, return_index=True, return_inverse=True); A = A[first]; r = [A[:, :3], A[:, 3:6], A[:, 6:9], A[:, 9:12], inv.ravel()]
    np.savez(f, **dict(zip('PNCEI', r))); return tuple(r)
