"""Leaf sprays (own drawing) and the rendered goods pages, added to the texture list. Run after textures.mjs / photo.py / goods.mjs."""
import json, numpy as np, shutil
from PIL import Image, ImageDraw
from scipy import ndimage as nd
M = json.load(open('out/tex.json')); S = 1024; K = 2; C = S * K // 2; rg = np.random.default_rng(8); im = Image.new('RGBA', (S * K, S * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); LI = M['mats'].index('leaf')
def leaf(ox, oy, x, y, a, L, wf, b, tip=.8):
    w = L * wf; t = np.linspace(0, 1, 11); e = np.sin(np.pi * t ** tip) * w; ca, sa = np.cos(a), np.sin(a); bend = rg.uniform(-.25, .25) * L * t * t; pt = lambda s, h, k: (x + ca * L * s - sa * (h + k), y + sa * L * s + ca * (h + k)); up = [pt(s, h, k) for s, h, k in zip(t, e, bend)]; dn = [pt(s, -h, k) for s, h, k in zip(t, e, bend)]; q = up + dn[::-1]
    if min(p[0] for p in q) < 10 or max(p[0] for p in q) > C - 10 or min(p[1] for p in q) < 10 or max(p[1] for p in q) > C - 10: return
    o = lambda l: [(p[0] + ox, p[1] + oy) for p in l]; tn = np.array([1, 1, .97]) * rg.uniform(.93, 1.05, 3); f = lambda k: (*np.clip(238 * b * k * tn, 0, 255).astype(int), 255); mid = [pt(s, 0, k) for s, k in zip(t, bend)]
    d.polygon(o(q), fill=f(1.)); d.polygon(o(dn + mid[::-1]), fill=f(.84)); d.line(o(mid), fill=f(.66), width=3)
    for s in range(2, 10, 2): d.line(o([mid[s], up[min(s + 1, 10)]]), fill=f(.86), width=2); d.line(o([mid[s], dn[min(s + 1, 10)]]), fill=f(.72), width=2)
def spray(q, wf, L0, L1, per, spread, depth=3, l0=.26, tip=.8):
    ox, oy = q % 2 * C, q // 2 * C; tw = []
    def br(x, y, a, l, w, k):
        x2, y2 = x + np.cos(a) * l, y + np.sin(a) * l; d.line([x + ox, y + oy, x2 + ox, y2 + oy], fill=(92, 72, 58, 255), width=max(3, int(w))); [tw.append((x + (x2 - x) * t, y + (y2 - y) * t, a, k)) for t in np.linspace(.35, 1, 4)]
        if k: [br(x2, y2, a + s, l * rg.uniform(.68, .92), w * .62, k - 1) for s in (-rg.uniform(.45, spread), rg.uniform(-.15, .2), rg.uniform(.45, spread))]
    br(C * .5, C * .99, -np.pi / 2, C * l0, 14, depth); lv = [(x + rg.normal(0, 10), y + rg.normal(0, 10), a + rg.choice([-1, 1]) * rg.uniform(.35, 1.2)) for x, y, a, k in tw if k < depth for _ in range(per)]
    for i in rg.permutation(len(lv)): leaf(ox, oy, *lv[i], rg.uniform(L0, L1), rg.uniform(*wf), rg.uniform(.72, 1.06), tip)
spray(0, (.26, .36), 58, 92, 2, .95); spray(1, (.26, .36), 58, 92, 2, 1.1); spray(2, (.07, .10), 150, 230, 2, .7, 2, .3, .6); spray(3, (.34, .44), 74, 110, 2, 1.0, 3, .24, .95)
a = np.asarray(im.resize((S, S), Image.LANCZOS)).astype(float); al = a[..., 3:] / 255; rgb = a[..., :3]
for _ in range(5): sm = nd.uniform_filter(rgb * (al > .3), (9, 9, 1)) / (nd.uniform_filter((al > .3) * 1., (9, 9, 1)) + 1e-3); fill = (al <= .3) & (sm.max(-1, keepdims=True) > 5); rgb = np.where(fill, sm, rgb); al = np.maximum(al, fill * .301)
al = np.asarray(im.resize((S, S), Image.LANCZOS))[..., 3:] / 255.; rgb = np.where(rgb.max(-1, keepdims=True) < 5, 150, rgb); Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'site/tex/{LI}.webp', quality=88, method=6, exact=True)
print('leaf cover', [(al[y:y + 512, x:x + 512] > .4).mean().round(2) for y in (0, 512) for x in (0, 512)])
# ---- goods
s2l = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); G0 = M.get('goods') or M['layers']; import glob; n = len(glob.glob('out/goods[0-9].webp')); IT = json.load(open('tools/goods.json'))
l2s = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055); GD = []
for i in range(n):  # deeper, richer colours than the raw renders
    a = s2l(np.asarray(Image.open(f'out/goods{i}.webp').convert('RGB')) / 255.); l = (a @ [.3, .55, .15])[..., None]; k = l ** 1.35 * 1.08; a = np.clip((l + (a - l) * 1.18) * k / (l + 1e-4), 0, 1); GD.append(a); Image.fromarray((l2s(a) * 255).round().astype(np.uint8)).save(f'site/tex/{G0 + i}.webp', quality=88, method=6)
for k, (p, x, y, w, h) in IT.items(): a = GD[p][int(y * S):int((y + h) * S), int(x * S):int((x + w) * S)]; M['items'][k] = dict(l=G0 + p, x=x + .0008, y=y + .0008, w=w - .0016, h=h - .0016, m=a.mean((0, 1)).round(4).tolist(), a=round(w / h, 4))
M['goods'] = G0; M['layers'] = G0 + n; json.dump(M, open('out/tex.json', 'w')); print('layers', M['layers'], 'goods from', G0)
