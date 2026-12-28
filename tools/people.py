"""The crowd: Microsoft Rocketbox avatars (MIT) at three levels of detail, one 1024 px page each, and motion-captured clips as joint matrices."""
import sys, gzip; sys.path.insert(0, 'tools')
from rig import *
from PIL import Image
AV = [('business-female-01', 'f'), ('business-female-03', 'f'), ('business-female-04', 'f'), ('female-adult-02', 'f'), ('female-adult-05', 'f'), ('female-adult-08', 'f'), ('female-adult-12', 'f'), ('female-adult-14', 'f'), ('female-adult-15', 'f'),
      ('business-male-01', 'm'), ('business-male-02', 'm'), ('business-male-06', 'm'), ('male-adult-02', 'm'), ('male-adult-07', 'm'), ('male-adult-10', 'm'), ('male-adult-13', 'm'), ('male-adult-17', 'm'), ('male-adult-18', 'm'), ('chef-female-01', 'f'), ('police-male-03', 'm')]
S = ' '; B = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [f'{s} {b}' for s in 'LR' for b in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0', 'Finger0', 'Finger01', 'Finger1', 'Finger11', 'Finger2', 'Finger21', 'Finger3', 'Finger31', 'Finger4', 'Finger41')]; B = ['Bip01 ' + b for b in B]; BI = {b: i for i, b in enumerate(B)}
W, H_ = 1024, 1024; REG = dict(body=(0, 0, 512, 1024), head=(512, 0, 512, 512), opac=(512, 512, 512, 512), extra=(512, 512, 512, 512))
blob = bytearray(); meta = dict(bones=len(B), people=[], clips={})
def add(a):
    while len(blob) % 4: blob.append(0)
    p = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return p
def kind(n): n = n.lower(); return 'head' if 'head' in n else 'opac' if 'opac' in n else 'body' if 'body' in n else 'skip' if 'pistol' in n else 'extra'
def anchor(g, i):  # nearest kept bone up the tree (face bones -> head, finger tips -> middle joint)
    n = g.names[i]; m = n[:-1] + '1' if n not in BI and 'Finger' in n and n.endswith('2') and len(n.split('Finger')[1]) == 2 else n
    if m in BI: return BI[m]
    return anchor(g, g.par[i]) if g.par[i] >= 0 else 0
rest = {}
def phone_box(sk):  # a lit phone held in the right hand; only drawn in the texting clip
    g, M, _ = sk; h = lambda b: M[BI['Bip01 R ' + b]]; hand, f = h('Hand'), [h(x) for x in ('Finger11', 'Finger21', 'Finger31')]; th = h('Finger01'); return hand, f, th
def person(name, sx):
    out = dict(name=name, sex=sx, lod=[]); full = Rig(name); R, P = full.world(); rest[sx] = (full, R, P); im = Image.new('RGBA', (W, H_), (0, 0, 0, 255)); J = full.J
    for m in J['materials']:
        k = kind(m['name']); 
        if k == 'skip': continue
        x, y, w, h = REG[k]; t = Image.open(full.dir / J['textures'][m['tex']]['file']).convert('RGBA').resize((w, h), Image.LANCZOS)
        a = np.asarray(t).astype(float)
        if k == 'opac': a[..., 3] = np.clip(a[..., 3] * 1.15, 0, 255)
        elif k == 'body':  # alpha marks cloth, so outfits can change colour without touching skin
            c = a[..., :3] / 255; hand = body_skin(full, c, m); d = np.linalg.norm((c / (c.sum(-1, keepdims=True) + .02) - hand / hand.sum()) * [1, 1, 1], axis=-1); sat = c.max(-1) - c.min(-1); lum = c.mean(-1); near = np.exp(-(d / .045) ** 2) * (lum > hand.mean() * .45); a[..., 3] = 255 * (1 - np.clip(near * 1.5, 0, 1))
        else: a[..., 3] = 255
        im.paste(Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA'), (x, y))
    im.save(f'site/tex/p{len(meta["people"])}.webp', quality=86, alpha_quality=80, exact=True, method=6)
    for l in (1, 2, 3):
        g = Rig(f'{name}_lod{l}'); jn = g.J['skins'][0]; mp = np.array([anchor(g, i) for i in jn]); ib = f32(g.dir / 'ibm0.f32', 16).reshape(-1, 4, 4).transpose(0, 2, 1); Rg, Pg = g.world(); sc = (Rg[jn] @ ib[:, :3, :3]).mean(0); of = (np.einsum('nij,nj->ni', Rg[jn], ib[:, :3, 3]) + Pg[jn]).mean(0); Ps, Ns, Us, Js, Ws, Is, n0 = [], [], [], [], [], [], 0
        node = [n for n in g.J['nodes'] if n['mesh'] >= 0][0]; ms = g.J['meshes']
        for m in ms:
            for p in m:
                k = kind(g.J['materials'][p['mat']]['name'])
                if k == 'skip' or (k == 'extra' and l == 3): continue
                r = lambda s, e: f32(g.dir / p['attr'][s][0], e); x, y, w, h = REG[k]; uv = r('TEXCOORD_0', 2).clip(.003, .997) * [w / W, h / H_] + [x / W, y / H_]; j = np.fromfile(g.dir / p['attr']['JOINTS_0'][0], '<u4').reshape(-1, 4); wt = r('WEIGHTS_0', 4).astype(float); jj = mp[j]
                full_w = np.zeros((len(jj), len(B))); [np.add.at(full_w, (np.arange(len(jj)), jj[:, q]), wt[:, q]) for q in range(4)]; o = np.argsort(-full_w, 1)[:, :4]; ww = np.take_along_axis(full_w, o, 1); ww /= ww.sum(1, keepdims=True); wi = np.floor(ww * 255 + .5).astype(int); wi[:, 0] += 255 - wi.sum(1)
                I = np.fromfile(g.dir / p['attr']['index'][0], '<u4'); 
                if k == 'opac' and l == 3: I = I.reshape(-1, 3); q = r('POSITION', 3)[I]; ar = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); I = I[ar > np.quantile(ar, .45)].ravel()
                pos = r('POSITION', 3) @ sc.T + of; nr = r('NORMAL', 3); Ps.append(np.c_[pos, np.zeros(len(pos))]); Ns.append(np.c_[nr / np.linalg.norm(nr, axis=1, keepdims=True) * 127, np.full(len(pos), dict(body=0, head=1, opac=2, extra=1)[k])]); Us.append(uv); Js.append(o); Ws.append(wi); Is.append(I + n0); n0 += len(pos)
        Ps, Ns, Us, Js, Ws, Is = map(np.concatenate, (Ps, Ns, Us, Js, Ws, Is))
        if l < 3 and sx in PH: # phone
            b, q = PH[sx]; c = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * [.036, .074, .0045]; F = [(0, 1, 3, 2, 0), (4, 6, 7, 5, 0), (0, 4, 5, 1, 0), (2, 3, 7, 6, 0), (0, 2, 6, 4, 0), (1, 5, 7, 3, 1)]
            for f in F: v = c[list(f[:4])] @ q[:, :3].T + q[:, 3]; nn = np.cross(v[1] - v[0], v[2] - v[0]); nn /= np.linalg.norm(nn); k = len(Ps); Ps = np.r_[Ps, np.c_[v, np.zeros(4)]]; Ns = np.r_[Ns, np.tile([*(nn * 127), 4 if f[4] else 3], (4, 1))]; Us = np.r_[Us, np.array([(0, 0), (1, 0), (1, 1), (0, 1)]) * .5]; Js = np.r_[Js, np.tile([b, 0, 0, 0], (4, 1))]; Ws = np.r_[Ws, np.tile([255, 0, 0, 0], (4, 1))]; Is = np.r_[Is, k + np.array([0, 1, 2, 0, 2, 3])]
        out['lod'].append(dict(n=len(Ps), i=len(Is), p=add(np.round(Ps * 16000).astype('<i2')), m=add(np.round(Ns).astype('i1')), u=add(np.round(Us * 65535).astype('<u2')), j=add(Js.astype('u1')), w=add(Ws.astype('u1')), x=add(Is.astype('<u2'))))
    meta['people'].append(out)
def body_skin(g, c, m):  # mean colour of the hands, read through the mesh
    for ms in g.J['meshes']:
        for p in ms:
            if g.J['materials'][p['mat']] is not m: continue
            j = np.fromfile(g.dir / p['attr']['JOINTS_0'][0], '<u4').reshape(-1, 4)[:, 0]; nm = np.array([g.names[i] for i in g.J['skins'][0]])[j]; k = np.array(['Finger' in x for x in nm]); uv = f32(g.dir / p['attr']['TEXCOORD_0'][0], 2)[k]; h, w = c.shape[:2]; px = c[(uv[:, 1] * h).astype(int).clip(0, h - 1), (uv[:, 0] * w).astype(int).clip(0, w - 1)]; return np.median(px, 0) + 1e-3
# ---- clips
def world_of(g, q, t): R, P = g.world(q, t); return R, P
def slerp(a, b, w): s = np.sign((a * b).sum(-1, keepdims=True)); s[s == 0] = 1; q = a * (1 - w) + b * s * w; return q / np.linalg.norm(q, axis=-1, keepdims=True)
def loop(q, t, n, start, L, k=24):  # n frames out of L (30 fps) with the end cross-faded into what comes before the start
    i0 = start + k; idx = np.arange(L); Q, X = q[i0 + idx].copy(), t[i0 + idx].copy()
    for j in range(k): w = (j + 1) / k; e = L - k + j; Q[e] = slerp(q[i0 + e], q[start + j], w); X[e] = t[i0 + e] * (1 - w) + t[start + j] * w
    s = np.arange(n) * L / n; a = s.astype(int); b = (a + 1) % L; f = (s - a)[:, None, None]; return slerp(Q[a], Q[b], f), X[a] * (1 - f) + X[b] * f
def best(q, t, L, k=24):  # start whose loop closes with the least movement
    g = [np.abs(1 - np.abs((q[s] * q[s + L]).sum(-1))).sum() + 4 * np.abs(t[s] - t[s + L]).sum() for s in range(0, max(1, len(q) - L - k - 1), 5)]; return int(np.argmin(g)) * 5
def glbclip(name, n, sec): g = Rig(name); q, t = g.clip(); L = min(int(sec * 30), len(q) - 30); return g, *loop(q, t, n, best(q, t, L), L)
cal = np.load(A / 'calib.npz'); 
def walkclip(name, n=32):  # -> matrices for the kept bones, forward travel removed
    b, R, P, M = fbx(name); P = P * .01; m = M['n']; pel = b.index('Bip01 Pelvis'); 
    d = (P[m - 1, pel, 2] - P[0, pel, 2]) * m / (m - 1); P = P - np.array([0, 0, 1.]) * (np.arange(m) / m * d)[:, None, None]; ix = [b.index(x) for x in B]; R, P = R[:, ix], P[:, ix]; q = m2q(R); s = np.arange(n) * m / n; a = s.astype(int); c = (a + 1) % m; f = (s - a)[:, None, None]; return q2m(slerp(q[a], q[c], f)), P[a] * (1 - f) + P[c] * f, d, M['dur']
CL = {'f': dict(walk='f_walk_neutral', stroll='f_walk_stroll_01', idle=('f-idle-neutral-02', 8), wait=('f-idle-waiting-01', 10), phone=('f-cell-phone-textmessage', 8), talk=('f-gestic-talk-neutral-01', 9), listen=('f-gestic-listen-neutral-02', 9), sit=('f-sit-table-idle-neutral-02', 9), work=('f-work-table', 6)),
      'm': dict(walk='m_walk_neutral', stroll='m_walk_slow_01', idle=('m-idle-neutral-01', 8), wait=('m-idle-waiting-02', 10), phone=('m-cell-phone-textmessage', 8), talk=('m-gestic-talk-relaxed-02', 9), listen=('m-gestic-listen-neutral-02', 9), sit=('m-sit-table-idle-neutral-02', 9), work=('m-work-table', 6))}
N = 64; tex = {}; PH = {}; hand = {}
for sx in 'fm':
    g0 = Rig('female-adult-05' if sx == 'f' else 'male-adult-02'); R0, P0 = g0.world(); R0 = R0 / np.linalg.norm(R0, axis=-2, keepdims=True); ii = [g0.ix[b] for b in B]; Ri = np.transpose(R0[ii], (0, 2, 1)); rows = []; off = 0; meta['clips'][sx] = {}
    def push(name, R, P, **k):
        global off
        R = R / np.linalg.norm(R, axis=-2, keepdims=True); M = np.zeros((len(R), len(B), 3, 4)); M[..., :3] = R @ Ri; M[..., 3] = P - np.einsum('nbij,bj->nbi', M[..., :3], P0[ii]); 
        meta['clips'][sx][name] = dict(row=sum(len(r) for r in rows), n=len(R), **k); rows.append(M); return M
    foot = lambda P: P[:, [BI['Bip01 L Toe0'], BI['Bip01 R Toe0']], 1].min(); toe0 = P0[[g0.ix['Bip01 L Toe0'], g0.ix['Bip01 R Toe0']], 1].min(); g = Rig(('f' if sx == 'f' else 'm') + '-umbrella-idle-01'); q, t = g.clip(); Ru, Pu = g.world(q[60:61], t[60:61]); Ru = Ru / np.linalg.norm(Ru, axis=-2, keepdims=True)
    for w in ('walk', 'stroll'):
        R, P, d, dur = walkclip(CL[sx][w]); R = R / np.linalg.norm(R, axis=-2, keepdims=True); P[..., 1] += toe0 - foot(P); push(w, R, P, d=round(float(d), 4), sec=dur)
        # the same walk, holding an umbrella: right arm taken from the umbrella capture, riding on the chest
        r2, p2 = R.copy(), P.copy(); sp = BI['Bip01 Spine2']; Rs, Ps = Ru[0, g.ix['Bip01 Spine2']], Pu[0, g.ix['Bip01 Spine2']]
        for bn in B:
            if ' R ' in bn and any(x in bn for x in ('Clav', 'Arm', 'arm', 'Hand', 'Finger')): i = BI[bn]; K = R[:, sp] @ Rs.T; r2[:, i] = K @ Ru[0, g.ix[bn]]; p2[:, i] = P[:, sp] + np.einsum('nij,j->ni', K, Pu[0, g.ix[bn]] - Ps)
        push(w + 'U', r2, p2, d=round(float(d), 4), sec=dur, hand=np.mean([p2[:, BI['Bip01 R Finger11']], p2[:, BI['Bip01 R Finger31']]], (0, 1)).round(3).tolist())
    for nm in ('idle', 'wait', 'phone', 'talk', 'listen', 'sit', 'work'):
        src, sec = CL[sx][nm]; g, q, t = glbclip(src, N, sec); R, P = g.world(q, t); jj = [g.ix[b] for b in B]; R, P = R[:, jj], P[:, jj]; c = P[:, 0].mean(0); P = P - [c[0], 0, c[2]]
        if nm != 'sit': P[..., 1] += toe0 - foot(P)
        yaw = 0; up = R[:, BI['Bip01 Pelvis']]; hips = P[:, BI['Bip01 L Thigh']].mean(0) - P[:, BI['Bip01 R Thigh']].mean(0); yaw = math.atan2(-hips[2], hips[0]); cy, sy = math.cos(-yaw), math.sin(-yaw); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); R = Y @ R; P = P @ Y.T; print(sx, nm, 'turned', round(math.degrees(yaw)), 'pelvis y', P[:, 0, 1].mean().round(3), 'head', P[:, 5].mean(0).round(2))
        push(nm, R, P, sec=sec, pel=round(float(P[:, 0, 1].mean()), 3))
        if nm == 'phone':
            i = lambda x: BI['Bip01 R ' + x]; palm = np.mean([P[0, i('Finger11')], P[0, i('Finger21')], P[0, i('Finger31')], P[0, i('Finger01')]], 0); head = P[0, BI['Bip01 Head']] + [0, .08, .08]; z = head - palm; z /= np.linalg.norm(z); x = P[0, i('Finger1')] - P[0, i('Finger4')]; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); Q = np.c_[x, y, z, palm + z * .012 + y * .03]; h = i('Hand'); Mh = rows[-1][0, h]; Ri_ = np.linalg.inv(Mh[:, :3]); PH[sx] = (h, np.c_[Ri_ @ Q[:, :3], Ri_ @ (Q[:, 3] - Mh[:, 3])])
    tex[sx] = np.concatenate(rows)
if __name__ == '__main__':
    for a, sx in AV: person(a, sx)
    h = max(len(t) for t in tex.values()); T = np.zeros((2 * h, len(B) * 3, 4), np.float16); T[:len(tex['f'])] = tex['f'].reshape(-1, len(B) * 3, 4); T[h:h + len(tex['m'])] = tex['m'].reshape(-1, len(B) * 3, 4); meta.update(mat=add(T), bw=len(B) * 3, bh=2 * h, half=h)
    gzip.open('site/data/people.bin', 'wb', 9).write(blob); json.dump(meta, open('site/data/people.json', 'w'), separators=(',', ':')); print('people', len(blob) / 1e6, 'MB', len(gzip.compress(bytes(blob), 9)) / 1e6, 'gz', [[l['i'] // 3 for l in p['lod']] for p in meta['people']], 'rows', h, {k: v.get('d') for k, v in meta['clips']['m'].items()}, meta['clips']['f']['walkU'])
