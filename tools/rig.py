"""Rocketbox people: reading the rig and bringing the walking captures (FBX) into the same bone frames as the avatars (GLB)."""
import json, math, numpy as np, pathlib
A = pathlib.Path(__import__('os').environ.get('PEOPLE_ASSETS', '../assets')); D = A / 'dump'
f32 = lambda p, k=0: (lambda a: a.reshape(-1, k) if k else a)(np.fromfile(p, '<f4'))
def q2m(q):
    q = q / np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))
def m2q(m):
    from scipy.spatial.transform import Rotation as R
    return R.from_matrix(m.reshape(-1, 3, 3)).as_quat().reshape(m.shape[:-2] + (4,))
class Rig:
    def __init__(s, name):
        s.dir = D / name; s.J = json.load(open(s.dir / 'scene.json')); N = s.J['nodes']; s.names = [n['name'] for n in N]; s.par = [-1] * len(N)
        for i, n in enumerate(N):
            for c in n['c']: s.par[c] = i
        s.t = np.array([n['t'] for n in N], float); s.q = np.array([n['r'] for n in N], float); s.s = np.array([n['s'] for n in N], float); s.ix = {n: i for i, n in enumerate(s.names)}
        o, done = [], set()
        def go(i):
            if i in done: return
            if s.par[i] >= 0: go(s.par[i])
            done.add(i); o.append(i)
        [go(i) for i in range(len(N))]; s.order = o
    def world(s, q=None, t=None):  # q: (...,nodes,4) local rotations -> world 3x4
        q = s.q if q is None else q; t = np.broadcast_to(s.t if t is None else t, q.shape[:-1] + (3,)); L = q2m(q) * s.s[:, None, :]; R = np.zeros(q.shape[:-1] + (3, 3)); P = np.zeros(q.shape[:-1] + (3,))
        for i in s.order:
            p = s.par[i]
            if p < 0: R[..., i, :, :] = L[..., i, :, :]; P[..., i, :] = t[..., i, :]
            else: R[..., i, :, :] = R[..., p, :, :] @ L[..., i, :, :]; P[..., i, :] = P[..., p, :] + np.einsum('...ij,...j->...i', R[..., p, :, :], t[..., i, :])
        return R, P
    def clip(s, k=0, fps=30):  # local q,t at 30 fps
        a = s.J['animations'][k]; T = max(f32(s.dir / (c['f'] + '_t.f32')).max() for c in a['ch']); n = int(round(T * fps)) + 1; tt = np.arange(n) / fps; q = np.tile(s.q, (n, 1, 1)); t = np.tile(s.t, (n, 1, 1))
        for c in a['ch']:
            if c['path'] == 'scale' or c['path'] == 'weights': continue
            ti = f32(s.dir / (c['f'] + '_t.f32')); v = f32(s.dir / (c['f'] + '_v.f32'), 4 if c['path'] == 'rotation' else 3).astype(float)
            if c['path'] == 'rotation':
                for i in range(1, len(v)):
                    if v[i] @ v[i - 1] < 0: v[i] *= -1
            o = np.stack([np.interp(tt, ti, v[:, j]) for j in range(v.shape[1])], 1)
            if c['path'] == 'rotation': q[:, c['node']] = o / np.linalg.norm(o, axis=1, keepdims=True)
            else: t[:, c['node']] = o
        return q, t
def fbx(name): M = json.load(open(A / 'fbx' / f'{name}.json')); d = np.fromfile(A / 'fbx' / f'{name}.f32', '<f4').reshape(M['n'], len(M['bones']), 7).astype(float); return [b.replace('_', ' ') for b in M['bones']], q2m(d[..., :4]), d[..., 4:], M
if __name__ == '__main__':
    m = Rig('f-idle-neutral-02'); q, t = m.clip(); R, P = m.world(q, t); b, Rf, Pf, M = fbx('f_idle_neutral_02'); n = min(len(R), len(Rf)); print(len(R), len(Rf), m.s[m.ix['Bip01 Pelvis']], m.names[-3:])
    c = [x for x in m.names if x in b]; gi = [m.ix[x] for x in c]; fi = [b.index(x) for x in c]; X = Pf[:n:20][:, fi].reshape(-1, 3); Y = P[:n:20][:, gi].reshape(-1, 3); x0, y0 = X.mean(0), Y.mean(0); U, S, V = np.linalg.svd((Y - y0).T @ (X - x0)); E = np.diag([1, 1, np.sign(np.linalg.det(U @ V))]); AA = U @ E @ V; sc = np.trace(np.diag(S) @ E) / ((X - x0) ** 2).sum(); print('axis', AA.round(3).tolist(), 'scale', sc, 'err', np.abs((X - x0) @ AA.T * sc - (Y - y0)).max())
    Rg = R / np.linalg.norm(R, axis=-2, keepdims=True); C = np.einsum('nbji,jk,nbkl->nbil', Rf[:n, fi], AA.T, Rg[:n, gi]) ; Cm = C.mean(0); dev = np.abs(C - Cm).max((0, 2, 3)); print('worst bones', sorted(zip(dev.round(3), c))[-6:]); u, _, v = np.linalg.svd(Cm); Cm = u @ v; print({k: Cm[i].round(2).tolist() for i, k in enumerate(c) if k in ('Bip01 L Thigh', 'Bip01 Pelvis')})
    np.savez(A / 'calib.npz', A=AA, names=np.array(c), C=Cm)
