"""Real surfaces: Poly Haven photo scans (CC0) as neutral, tintable layers with a matching normal+roughness layer, and rooms cut from CC0 panoramas for lit windows."""
import json, sys, os, numpy as np, pathlib
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
A = pathlib.Path(os.environ.get('PEOPLE_ASSETS', '../assets')); M = json.load(open('out/tex.json')); IX = {n: i for i, n in enumerate(M['mats'])}; S = 1024; NS = 512
s2l = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); l2s = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
rd = lambda p: np.asarray(Image.open(p).convert('RGB').resize((S, S), Image.LANCZOS)) / 255.
# layer: (scan, chroma kept, contrast, rotate, roughness scale)
PH = dict(concrete=('concrete_wall_008', .8, 1.5, 0, 1.), tile=('long_white_tiles', .7, 1.1, 1, .8), brick=('red_brick', .35, .85, 0, 1.), shutter=('painted_metal_shutter', .8, 1.1, 0, .8), wood=('japanese_cedar_planks', .15, 1., 0, .75), plaster=('painted_plaster_wall', .8, 1.6, 0, 1.), paving=('brick_pavement_02', .7, .9, 0, .9), asphalt=('asphalt_04', .8, 1.3, 0, .9), slab=('large_floor_tiles_02', .5, .8, 0, .75),
          tile2=('rectangular_facade_tiles', .8, 1.5, 0, .8), bark=('japanese_zelkova_bark', .5, .8, 0, 1.), clad=('exterior_wall_cladding', .8, 1.2, 0, .8), stone=('granite_tile_04', .7, .9, 0, .7))
def save(i, a, q=86): Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).save(f'site/tex/{i}.webp', quality=q, method=6)
def savn(i, n, r):  # normal xy + roughness
    a = np.dstack([n[..., 0], n[..., 1], r]); im = Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).resize((NS, NS), Image.BOX); im.save(f'site/tex/n{i}.webp', lossless=True, quality=60, method=6)
for k, (f, chroma, con, rot, rs) in PH.items():
    c = s2l(rd(A / f'ph/{f}_diff.jpg')); n = rd(A / f'ph/{f}_nor_gl.jpg'); arm = rd(A / f'ph/{f}_arm.jpg')
    if rot: c, arm = np.rot90(c), np.rot90(arm); n = np.rot90(n).copy(); n = np.dstack([1 - n[..., 1], n[..., 0], n[..., 2]])
    c = c / c.mean((0, 1)); l = c.mean(-1, keepdims=True); c = l + (c - l) * chroma; c = np.clip(c, .02, None) ** con * (.75 + .25 * arm[..., :1]); c = .72 * c / c.mean(); 
    save(IX[k], l2s(np.minimum(c, 1 - .12 * np.exp(-(c - .8).clip(0) * 4)))); savn(IX[k], n[..., :2], arm[..., 1] * rs)
def bump(h, k): gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.dstack([-gx * k, gy * k, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n[..., :2] * .5 + .5
for k, (st, ro) in dict(white=(0, .5), panel=(2.5, .38), ceiling=(3, .9), city=(0, .3), tactile=(5, .6), carpet=(1.5, .95)).items():
    h = nd.gaussian_filter(rd(f'site/tex/{IX[k]}.webp').mean(-1), 1.2, mode='wrap') if st else np.zeros((S, S)); savn(IX[k], bump(h, st), np.full((S, S), ro))
# ---- rooms: a 90 degree view from the middle of each panorama; the window shader wraps it round a box
ROOMS = [('clothing-store_14766415', .55, 's'), ('clothing-store_511b3553', .5, 's'), ('clothing-store_de426690', .7, 's'), ('clothing-store_de426690', .12, 's'), ('clothing-store_c1745735', .47, 's'), ('shop-room_2472005c', .13, 's'), ('grocery-store_927e3965', .1, 's'), ('phone_shop', .52, 's'), ('shoe-store_245c747c', .75, 's'), ('shoe-store_4707d4b6', .5, 's'), ('decor_shop', .75, 's'), ('snooker-room_89de5127', .6, 'f'),
         ('bar_211f87d7', .72, 'f'), ('bar_58a2e6fb', .5, 'f'), ('bar_77576013', .4, 'f'), ('tearoom_99c49ba3', .75, 'f'), ('tea-room_49e6aad5', .3, 'f'), ('tea-room_61ca1d73', .5, 'f'), ('warm_bar', .58, 'f'), ('comfy_cafe', .12, 'f'), ('open-restaurant_e6467577', .8, 'f'), ('billiard_hall', .15, 'f'),
         ('office_4acb5f00', .57, 'o'), ('newman_cafeteria', .2, 'o'), ('library_8420c320', .25, 'o'), ('workroom_6a088747', .5, 'o'),
         ('living-room_5e1de27f', .5, 'h'), ('living-room_c6bcecce', .42, 'h'), ('kitchen_6e97c99a', .35, 'h'), ('kitchen_8e5dd856', .5, 'h'), ('hotel_room', .22, 'h'), ('living-room_dc98ca7a', .42, 'h')]
if 'room0' in IX:
    meta = []; Q = 256; pg = [np.zeros((S, S, 3)) for _ in range(2)]
    for i, (n, yaw, kind) in enumerate(ROOMS):
        p = s2l(np.asarray(Image.open(A / f'hprev/{n}.jpg').convert('RGB')) / 255.); H, W = p.shape[:2]; u, v = np.meshgrid((np.arange(Q) + .5) / Q * 2 - 1, 1 - (np.arange(Q) + .5) / Q * 2); lon = np.arctan2(u, 1); lat = np.arctan2(v * .98, np.hypot(u, 1)); x = ((yaw + lon / (2 * np.pi)) * W) % W; y = (.5 - lat / np.pi) * H
        r = np.dstack([nd.map_coordinates(np.pad(p[..., c], ((0, 0), (0, 2)), 'wrap'), [y, x], order=1, mode='nearest') for c in range(3)]); r = r / np.quantile(r.mean(-1), .9) * .62; r = np.minimum(r, .95); r = r * (1 - .25 * np.clip(np.hypot(u, v) - .7, 0, 1))[..., None]; pg[i // 16][(i % 16) // 4 * Q:(i % 16) // 4 * Q + Q, i % 4 * Q:i % 4 * Q + Q] = r; meta.append(dict(l=IX['room0'] + i // 16, x=i % 4 / 4, y=(i % 16) // 4 / 4, m=[round(float(z), 3) for z in r.mean((0, 1))], k=kind))
    for i in (0, 1): save(IX['room0'] + i, l2s(pg[i]), 88)
    json.dump(meta, open('out/rooms.json', 'w'))
print('photo layers done', {k: v for k, v in IX.items() if k in PH or k in ('room0', 'leaf')})

if os.path.exists('out/goods0.webp'): exec(open('tools/extra.py').read())
