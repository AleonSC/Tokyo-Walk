"""Street-level parts: signs, lanterns, stairs, shop fronts, facades and whole buildings."""
from geo import *
GH, FH = 3.4, 3.2
_v = [f'v{i}' for i in range(40)]; rnd.shuffle(_v); _vi = 0
def nextv(tag=None):
    global _vi; _vi += 1; return _v[_vi % len(_v)]
WARM, COOL, WHITE = '#ffd9a0', '#dcecff', '#fff4e2'
BLADE = 1.5
def blade(F, x, y, item=None, w=.9, z0=.12, t=.22, e=BLADE, top=None):
    """Sign projecting from the wall towards the street, readable from both sides. y = bottom."""
    item = item or nextv(); h = w / ITEM[item]['a']
    if top: y = top - h
    quad(F, (x + t / 2, y, z0 + w), (0, 0, -w), (0, h, 0), item=item, e=e); quad(F, (x - t / 2, y, z0), (0, 0, w), (0, h, 0), item=item, e=e)
    box(F, (x - t / 2, y - .03, z0 - .02), (x + t / 2, y, z0 + w + .02), c=.12, faces='fbtd', sub=3); box(F, (x - t / 2, y + h, z0 - .02), (x + t / 2, y + h + .04, z0 + w + .02), c=.12, faces='fbtd', sub=3)
    quad(F, (x - t / 2, y, z0 + w), (t, 0, 0), (0, h, 0), c=.12, sub=3)
    for q in (y + .3, y + h - .3): box(F, (x - .02, q, 0), (x + .02, q + .04, z0), c=.05, faces='lrtd', sub=3)
    m = np.array(ITEM[item]['m']); glow(F.p([x, y + h / 2, z0 + w / 2]), max(w, h) * .95, m, .16 * e); return y + h
def fascia(F, x0, x1, y, item, h=None, z=.0, t=.18, e=1.35):
    a = ITEM[item]['a']; w = x1 - x0; h = h or min(.72, w / a); w2 = min(w, h * a); m = (x0 + x1) / 2; a0, a1 = m - w2 / 2, m + w2 / 2
    if w - w2 > .05: box(F, (x0, y, z), (x1, y + h, z + t - .03), c=col('#1a1614') if rnd.random() < .5 else col('#2a2c30'), faces='flrtd')
    quad(F, (a0, y, z + t), (w2, 0, 0), (0, h, 0), item=item, e=e); box(F, (a0, y, z), (a1, y + h, z + t), c=.1, faces='lrtd', sub=2); glow(F.p([m, y + h / 2, z + t + .15]), w2 * .62, np.array(ITEM[item]['m']), .12 * e); return h
def board(F, x, y, w, item, z=.25, e=1.25, frame=True):
    h = w / ITEM[item]['a']; quad(F, (x, y, z), (w, 0, 0), (0, h, 0), item=item, e=e, sub=2.5)
    if frame: box(F, (x - .08, y - .08, 0), (x + w + .08, y + h + .08, z - .03), c=.08, faces='flrtd', sub=3)
    glow(F.p([x + w / 2, y + h / 2, z + .3]), max(w, h) * .6, np.array(ITEM[item]['m']), .10 * e); return y + h
def lantern(F, x, y, z, item='lan1', r=.24, h=.62, e=1.5, light=1.):
    Q = F.at(x, y, z); prof = [(r * .62, 0), (r * .9, h * .14), (r, h * .35), (r, h * .65), (r * .9, h * .86), (r * .62, h)]; lathe(Q, prof, 14, item=item, e=e)
    lathe(Q, [(r * .6, -.05), (r * .64, 0.02)], 10, c=.03); lathe(Q, [(r * .64, h - .02), (r * .6, h + .06)], 10, c=.03); disc(Q, 0, h + .06, 0, r * .6, 10, c=.03); disc(Q, 0, -.05, 0, r * .6, 10, c=.03, up=-1); tube(F, [(x, y + h + .05, z), (x, y + h + .2, z)], .01, 3, .03)
    m = np.array(ITEM[item]['m']); points.append((F.p([x, y + h / 2, z]), m * e * (2 * r * h) * math.pi / 2 * light, r + .22)); glow(F.p([x, y + h / 2, z]), r * 4.2, m, .30 * e)
def bulb(F, x, y, z, c=WARM, power=.5, r=.05, cord=.4):
    lathe(F.at(x, y, z), [(.002, -r), (r * .5, -r * .87), (r * .87, -r * .5), (r, 0), (r * .85, r * .55), (r * .5, r * 1.05), (.012, r * 1.4)], 10, c=c, e=5); points.append((F.p([x, y, z]), col(c) * power, r + .06)); glow(F.p([x, y, z]), .5, c, .5)
    if cord: tube(F, [(x, y + r, z), (x, y + cord, z)], .006, 3, .02)
def lightpanel(F, x0, x1, z0, z1, y, c=WHITE, e=3.):  # faces down
    quad(F, (x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), c=c, e=e, refl=False, sub=2)
def strip(F, a, b, c, e=4., r=.018):  # neon tube
    a, b = np.array(a, float), np.array(b, float); tube(F, [a, b], r, 4, c, e=e); L = np.linalg.norm(b - a); n = max(1, round(L / 1.)); C = col(c)
    for i in range(n): points.append((F.p(a + (b - a) * (i + .5) / n), C * e * 2 * r * L / n * .8, r + .07))
    glow(F.p((a + b) / 2), L * .5 + .2, c, .22)
def noren(F, x0, x1, y, z, item, h=None, n=4):
    w = x1 - x0; h = h or w / ITEM[item]['a']; it = ITEM[item]
    for i in range(n):
        a = i / n; g = .012; k = rnd.uniform(-.03, .05); o = (x0 + w * a + g, y - h, z + k); u = (w / n - 2 * g, 0, 0); v = (0, h, -k); quad(F, o, u, v, item=item, crop=(a, 0, a + 1 / n, 1), sub=.7); quad(F, (o[0] + u[0], o[1], o[2] - .004), (-u[0], 0, 0), v, item=item, crop=(a, 0, a + 1 / n, 1), sub=.7, flip=True)
    tube(F, [(x0 - .06, y, z), (x1 + .06, y, z)], .016, 4, '#5a3a1c')
def standsign(F, x, z, item='stand0', yaw=0, w=.46, e=1.7, solid=True):
    h = w / ITEM[item]['a']; Q = F.at(x, .12, z, yaw)
    quad(Q, (-w / 2, 0, .1), (w, 0, 0), (0, h, 0), item=item, e=e); quad(Q, (w / 2, 0, -.1), (-w, 0, 0), (0, h, 0), item=item, e=e); box(Q, (-w / 2 - .03, -.05, -.1), (w / 2 + .03, h + .04, .1), c=.35, faces='lrtd'); 
    for s in (-1, 1): box(Q, (s * (w / 2 - .02) - .02, -.12, -.2), (s * (w / 2 - .02) + .02, -.05, .2), c=.3)
    glow(Q.p([0, h / 2, 0]), .8, np.array(ITEM[item]['m']), .16)
    if solid: collide(Q, -w / 2, w / 2, -.2, .2, -.1, 1.2)
def aframe(F, x, z, item, yaw=0, w=.55, lit=.25):
    h = w / ITEM[item]['a'] if ITEM[item]['a'] < 1 else .85; Q = F.at(x, 0, z, yaw)
    for s in (0, 180): q = Q.at(0, 0, 0, s); quad(q, (-w / 2, .06, .24), (w, 0, 0), (0, h, -.2), item=item, e=lit, light=0, refl=False)
    box(Q, (-w / 2, 0, -.24), (w / 2, .06, .24), c='#4a2c14'); collide(Q, -w / 2, w / 2, -.22, .22, 0, 1)
def pipe(F, x, y0, y1, z=.06, r=.04, c=.35): tube(F, [(x, y0, z), (x, y1, z)], r, 5, c)
def acunit(F, x, y, z=.02): put(F, 'street_ac_unit', x, y, z + .3, 0, .75, solid=False); box(F, (x - .42, y - .05, 0), (x + .42, y, .58), c=.2, faces='flrtd', sub=3)
def awning(F, x0, x1, y, d=.9, c1='#b3150b', c2='#f2ead6', drop=.42):
    n = max(3, round((x1 - x0) / .4)); w = (x1 - x0) / n
    for i in range(n): c = c1 if i % 2 == 0 else c2; o = x0 + i * w; quad(F, (o, y - drop, d), (w, 0, 0), (0, drop, -d), c=c, sub=.6); quad(F, (o + w, y - drop, d - .01), (-w, 0, 0), (0, drop, -d), c=np.array(col(c)) * .7, sub=.6); quad(F, (o, y - drop - .16, d), (w, 0, 0), (0, .16, 0), c=c)
def door(F, x0, x1, y, h, item, z, e=.5, solid=True, light=.5):
    quad(F, (x0, y, z), (x1 - x0, 0, 0), (0, h, 0), item=item, e=e, light=light)
    if solid: collide(F, x0, x1, z - .1, z, y, y + h)
# ---------- rooms and stairs
def room(F, x0, x1, z0, z1, y0, y1, wm='plaster', wc=.6, fm='wood', fc='#8a5a34', cm='white', cc=.5, front=(), back=(), left=(), right=(), sides='fblr', wainscot=None):
    """Inward-facing shell. Holes per wall in metres from that wall's left end as seen from inside."""
    k = dict(mat=wm, c=wc)
    if 'b' in sides: wall(F, (x0, z0), (x1, z0), y0, y1, back, **k)
    if 'r' in sides: wall(F, (x1, z0), (x1, z1), y0, y1, right, **k)
    if 'f' in sides: wall(F, (x1, z1), (x0, z1), y0, y1, front, **k)
    if 'l' in sides: wall(F, (x0, z1), (x0, z0), y0, y1, left, **k)
    quad(F, (x0, y0, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), mat=fm, c=fc); quad(F, (x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), mat=cm, c=cc); floor(F, x0 - .1, x1 + .1, z0 - .1, z1 + .1, y0)
STY = dict(
    red=dict(w='#a8452e', wm='wood', s='#9c2a18', r='#6e160c', c='#5a1a10', light='#ff5a34', e=2.2), plain=dict(w='#b9b2a4', wm='plaster', s='#8f8c86', r='#6f6c66', c='#a8a49a', light='#fff0d6', e=3.2),
    neon=dict(w='#251238', wm='white', s='#33253f', r='#1c1226', c='#150c20', light='#ff4fc8', e=2.5), blue=dict(w='#16254e', wm='tile', s='#4a4f5c', r='#2f3442', c='#111a33', light='#6ec4ff', e=2.6),
    tile=dict(w='#e8e2d2', wm='tile', s='#a59f94', r='#7c776d', c='#d8d2c4', light='#fffdf2', e=3.4), wood=dict(w='#8a5a30', wm='wood', s='#7a4c28', r='#4f2f17', c='#5a3a20', light='#ffc37a', e=2.6), concrete=dict(w='#9a9a98', wm='concrete', s='#8c8c8a', r='#6a6a68', c='#8a8a88', light='#e8f2ff', e=2.6))
RUN, RISE = .27, .17
def stairs(F, a, b, dy, style='plain', dep=None, door_item=None, side=None, sdoor=(None, None), landing=1.15, item=None, posters=True, handrail=True, fh=2.65, z_start=-.25):
    """Straight flight going inward (-z) by dy metres (up or down) between x=a and x=b.
    side='l'/'r' leaves an opening in that wall at the landing for a room. Returns landing z range and height."""
    S = STY[style]; n = max(3, round(abs(dy) / RISE)); rise = dy / n; zs = z_start; ze = zs - n * RUN; zl = ze - landing; up = dy > 0; w = b - a; lo, hi = min(0, dy), max(0, dy); top = hi + 2.5 if up else 2.6
    for i in range(n):  # treads and risers
        z = zs - i * RUN
        if up: quad(F, (a, i * rise, z), (w, 0, 0), (0, rise, 0), c=S['r'], sub=.9); quad(F, (a, (i + 1) * rise, z), (w, 0, 0), (0, 0, -RUN), mat='wood' if S['wm'] == 'wood' else 'concrete', c=S['s'], sub=.9); quad(F, (a, (i + 1) * rise + .004, z + .005), (w, 0, 0), (0, 0, -.045), c=np.array(col(S['r'])) * .5 if S['wm'] == 'wood' else col('#c9b24a') * .8, sub=.9)
        else: quad(F, (b, (i + 1) * rise, z - RUN * 0), (-w, 0, 0), (0, -rise, 0), c=S['r'], sub=.9) if False else quad(F, (a, (i + 1) * rise, z), (w, 0, 0), (0, 0, -RUN), mat='concrete', c=S['s'], sub=.9); quad(F, (b, (i + 1) * rise, z), (-w, 0, 0), (0, -rise, 0), c=S['r'], sub=.9) ; quad(F, (a, (i + 1) * rise + .004, z - RUN + .05), (w, 0, 0), (0, 0, -.045), c=col('#d8b93a') * .8, sub=.9)
    quad(F, (a, dy, ze), (w, 0, 0), (0, 0, -landing), mat='concrete' if S['wm'] != 'wood' else 'wood', c=S['s'], sub=.9); quad(F, (a, 0.002, .02), (w, 0, 0), (0, 0, zs - .02), mat='concrete', c=S['s'], sub=.9)
    floor(F, a, b, zs - .02, .05, 0); floor(F, a, b, ze, zs, dy, 0); floor(F, a, b, zl, ze + .02, dy)
    bot = lo
    def side_w(x, flip, hs):  # side wall as slices following the flight so no wall shows under the stairs
        p0, p1 = ((x, 0), (x, zl)) if not flip else ((x, zl), (x, 0)); L = -zl; h2 = [((zq0 if not flip else L - zq1), (zq1 if not flip else L - zq0), h0, h1) for zq0, zq1, h0, h1 in hs]; wall(F, p0, p1, bot, top, h2, mat=S['wm'], c=S['w'], sub=1.0)
    hl = [(-ze + .1, -ze + .1 + .9, dy, dy + 2.05)]
    side_w(a, False, hl if side == 'l' else []); side_w(b, True, hl if side == 'r' else [])
    wall(F, (a, zl), (b, zl), dy, top if up else dy + 2.6, mat=S['wm'], c=S['w'])
    # ceiling: sloped with the flight
    if up:
        quad(F, (a, fh, -.12), (w, 0, 0), (0, 0, .12), c=S['c']); k = 6
        zc = zs - RUN * 2.2; quad(F, (a, fh, zc), (w, 0, 0), (0, 0, -zc - .12), mat='white', c=S['c'], sub=.9); quad(F, (a, top, ze - .3), (w, 0, 0), (0, fh - top, zc - ze + .3), mat='white', c=S['c'], sub=.9); quad(F, (a, top, zl), (w, 0, 0), (0, 0, ze - .3 - zl), c=S['c'])
    else:
        z2 = zs - RUN * 3.5; ct = dy + 2.45; quad(F, (a, 2.6, z2), (w, 0, 0), (0, 0, -z2), c=S['c'], sub=.9); quad(F, (a, ct, ze), (w, 0, 0), (0, 2.6 - ct, z2 - ze), c=S['c'], sub=.9); quad(F, (a, ct, zl), (w, 0, 0), (0, 0, ze - zl), c=S['c'])
    m = (a + b) / 2; P = lambda t: (zs + (ze - zs) * t, dy * t)
    for t in (.18, .55, .95):  # lights along the ceiling
        z, y = P(t); yy = min(y + 2.3, fh - .06) if up and t < .3 else (min(2.5, y + 2.3 + (0 if up else .15)))
        if up: yy = fh - .08 if t < .3 else min(top - .1, fh + (top - fh) * np.clip((zs - RUN * 2.2 - z) / (zs - RUN * 2.2 - ze + .3), 0, 1) - .12)
        else: yy = 2.48 if t < .3 else 2.6 + (dy + 2.45 - 2.6) * np.clip((zs - RUN * 3.5 - z) / (zs - RUN * 3.5 - ze), 0, 1) - .12
        if style in ('neon', 'blue'):
            for x in (a + .04, b - .04): strip(F, (x, yy - .1, z + .5), (x, yy - .1 - (0 if t < .3 else -np.sign(dy) * 0), z - .5), S['light'], 3.5)
        else: box(F, (m - .07, yy, z - .3), (m + .07, yy + .05, z + .3), c=S['light'], e=S['e'], faces='flrdb', refl=False); 
        points.append((F.p([m, yy - .12, z]), col(S['light']) * S['e'] * (.75 if style == 'red' else .4), .1))
    if handrail:
        for x in (a + .07, b - .07):
            if abs(b - a) > 1.15 or x > m: tube(F, [(x, .9, zs + .1), (x, dy + .9, ze), (x, dy + .9, ze - .3)], .02, 5, '#c8a24a' if S['wm'] == 'wood' else .6)
    if posters:
        for i, t in enumerate((.3, .5, .72)): z, y = P(t); it = rnd.choice(['paper0', 'paper2', 'paper7', 'b_live', 'b_cat', 'b_beer', 'b_tea', 'paper6']); h = .62; ww = h * ITEM[it]['a']; quad(F, (a + .012, y + 1.15, z + ww / 2), (0, 0, -ww), (0, h, 0), item=it, sub=.7) if i % 2 == 0 else quad(F, (b - .012, y + 1.15, z - ww / 2), (0, 0, ww), (0, h, 0), item=it, sub=.7)
    if door_item: d = min(w - .16, .95); door(F, m - d / 2, m + d / 2, dy, 2.05, door_item, zl + .03, e=.9); points.append((F.p([m, dy + 2.2, zl + .35]), col(S['light']) * 1.1, .1))
    if item: h = .32; ww = min(w - .1, h * ITEM[item]['a']); quad(F, (m - ww / 2, dy + 2.1, zl + .05), (ww, 0, 0), (0, h, 0), item=item, e=1.3)
    return dict(ze=ze, zl=zl, y=dy, x0=a, x1=b, top=top, n=n)
def entrance_trim(F, a, b, c='#7a160c', h=2.65, w=.09, d=.1):  # painted door frame
    box(F, (a - w, 0, -.08), (a, h + w, d), c=c, sub=1.2); box(F, (b, 0, -.08), (b + w, h + w, d), c=c, sub=1.2); box(F, (a, h, -.08), (b, h + w, d), c=c, sub=1.2)
# ---------- shop fronts
def gondola(F, x, y, z, yaw=0, w=1.25, h=1.5, d=.42):
    """Shop shelf: printed goods set back between real shelf boards, so it has depth without thousands of triangles."""
    Q = F.at(x, y, z, yaw); quad(Q, (-w / 2, .12, d * .55), (w, 0, 0), (0, h - .16, 0), item='shelf_goods', e=.3, light=0, refl=False, sub=.8, crop=(rnd.choice((0, .45)), 0, rnd.choice((.5, .55)) + .45, 1) if False else (0, 0, .62, 1)); box(Q, (-w / 2 - .03, 0, 0), (-w / 2, h, d), c=.55, faces='flrt'); box(Q, (w / 2, 0, 0), (w / 2 + .03, h, d), c=.55, faces='flrt'); box(Q, (-w / 2, 0, 0), (w / 2, .12, d), c=.3, faces='ft'); box(Q, (-w / 2, h - .05, 0), (w / 2, h, d), c='#d8231c', faces='ftdb')
    for k in range(1, 4): quad(Q, (-w / 2, .12 + k * (h - .16) / 4, d), (w, 0, 0), (0, 0, -d * .45), c=.7, sub=2); quad(Q, (-w / 2, .1 + k * (h - .16) / 4, d), (w, 0, 0), (0, .03, 0), c='#ffe14a', sub=2)
KIND = dict(
    ramen=dict(w='#c98a4e', wm='wood', f='#5c4030', l=WARM, e=2.6, back='shelf_bottle', n='noren1', lan='lan1', dr='door_lattice', front='counter'), izakaya=dict(w='#7a4a24', wm='wood', f='#4a3020', l='#ffc27a', e=2.4, back='shelf_bottle', n='noren2', lan='lan2', dr='door_lattice', front='lattice'),
    sushi=dict(w='#d8b27a', wm='wood', f='#6a5a48', l=WARM, e=2.8, back='shelf_bottle', n='noren4', lan='lan4', dr='door_lattice', front='counter'), soba=dict(w='#cdb588', wm='plaster', f='#5a4a3a', l=WARM, e=2.6, back='shelf_bottle', n='noren3', lan='lan3', dr='door_lattice', front='lattice'),
    drug=dict(w='#ffffff', wm='white', f='#c8d0d4', l='#f4fbff', e=3.6, back='shelf_goods', dr=None, front='goods'), mart=dict(w='#ffffff', wm='white', f='#d8dcdc', l='#f4fbff', e=4., back='shelf_goods', dr='door_glass', front='window'),
    books=dict(w='#6a4a2c', wm='wood', f='#6a4a30', l=WARM, e=2.6, back='shelf_books', dr=None, front='books'), records=dict(w='#2a2f3c', wm='white', f='#3c3a40', l='#ffe2b8', e=2.6, back='shelf_records', dr='door_glass', front='window'),
    clothes=dict(w='#e8e4dc', wm='plaster', f='#8a7a68', l=WHITE, e=3., back=None, dr=None, front='clothes'), flowers=dict(w='#dfeadc', wm='plaster', f='#8a9a88', l='#f6fff0', e=3., back=None, dr=None, front='flowers'),
    cafe=dict(w='#8a5c38', wm='wood', f='#5a3a22', l='#ffcf94', e=2.4, back='shelf_bottle', dr='door_wood', front='window'), game=dict(w='#33206a', wm='white', f='#40306a', l='#b48cff', e=2.6, back=None, dr=None, front='claw'),
    bakery=dict(w='#e2c69a', wm='wood', f='#8a6a48', l=WARM, e=3., back='shelf_goods', dr='door_glass', front='case'), laundry=dict(w='#dff0fa', wm='tile', f='#b8c4cc', l='#eef8ff', e=3.4, back=None, dr=None, front='laundry'), takoyaki=dict(w='#9a5a38', wm='wood', f='#6a5a50', l=WARM, e=3., back='shelf_goods', lan='lan1', dr=None, front='stall'), fruit=dict(w='#d8cdb4', wm='plaster', f='#7a7468', l=WHITE, e=3., back='shelf_goods', dr=None, front='fruit'))
def shop(F, x0, x1, kind, sign=None, D=2.7, fh=2.62):
    K = KIND[kind]; w = x1 - x0; a, b = x0 + .14, x1 - .14; z1, z0 = -.14, -D
    wall(F, (x0, 0), (x1, 0), 0, GH, [(.14, w - .14, 0, fh)], reveal=.14, mat='plaster', c=.35, solid=False); collide(F, x0, a, -.14, 0); collide(F, b, x1, -.14, 0)
    quad(F, (a, .012, .01), (b - a, 0, 0), (0, 0, -.18), mat='concrete', c=.35)
    room(F, a, b, z0, z1, .02, fh, wm=K['wm'], wc=K['w'], fm='slab' if K['wm'] != 'wood' else 'wood', fc=K['f'], cc=.7, sides='blr')
    n = max(1, round(w / 2.4))
    for i in range(n): x = a + (b - a) * (i + .5) / n; lightpanel(F, x - .55, x + .55, z0 * .5 - .16, z0 * .5 + .16, fh - .02, K['l'], K['e'])
    points.append((F.p([(a + b) / 2, fh - .5, -.7]), col(K['l']) * .5, .1))
    if K['back']:
        hh = 1.45; ww = hh * 2; k = max(1, round((b - a) / ww)); ww = (b - a) / k
        for i in range(k): quad(F, (a + i * ww, .75, z0 + .06), (ww, 0, 0), (0, hh, 0), item=K['back'], e=.28, light=0, refl=False)
        box(F, (a, 0, z0), (b, .75, z0 + .3), c=np.array(col(K['w'])) * .6, faces='ft')
    fr = K['front']; closed = K['dr'] is not None; dw = {'door_lattice': 1.7, 'door_glass': 1.7, 'door_wood': .9}.get(K['dr'], 0); d0 = b - dw - .1 if rnd.random() < .5 else a + .1
    if closed:
        door(F, d0, d0 + dw, 0, 2.1, K['dr'], -.2, e=.75); spans = [(a, d0), (d0 + dw, b)]
        box(F, (d0 - .05, 2.1, -.24), (d0 + dw + .05, fh, -.18), mat='wood', c='#4a2c16', faces='f')
        for s0, s1 in spans:
            if s1 - s0 < .25: box(F, (s0, 0, -.22), (s1, fh, -.18), mat='wood', c='#4a2c16', faces='f'); continue
            sill = .55 if fr != 'window' else .3; box(F, (s0, 0, -.24), (s1, sill, -.14), mat='wood' if K['wm'] == 'wood' else 'tile', c=np.array(col(K['w'])) * .55, faces='ft'); quad(F, (s0, sill, -.18), (s1 - s0, 0, 0), (0, fh - sill, 0), c='#9fc4d8', grp='glass'); 
            for q in np.arange(s0, s1 + .01, max(.9, (s1 - s0) / max(1, round((s1 - s0) / 1.2)))): box(F, (q - .025, sill, -.21), (q + .025, fh, -.15), c=.06 if K['wm'] != 'wood' else '#3a2212', faces='flr')
            if fr in ('lattice',):
                for q in np.arange(s0 + .1, s1, .14): box(F, (q - .018, sill, -.17), (q + .018, fh, -.12), c='#3a2212', faces='flr', sub=2)
            collide(F, s0, s1, -.25, -.12)
        if K.get('n'): noren(F, d0 + .05, d0 + dw - .05, 2.3, .16, K['n'], h=.62)
        if fr == 'counter':
            box(F, (a, .0, z0 + .75), (b, 1.0, z0 + 1.15), mat='wood', c='#9a6a3a', faces='ftlr')
            for q in np.arange(a + .5, b - .3, .75): put(F, 'chair_bar_stool', q, 0, z0 + 1.55, s=.9, solid=False)
            for q in np.arange(a + .5, b - .3, .75): lathe(F.at(q, 1.0, z0 + 1.0), [(.05, 0), (.1, .06), (.105, .07)], 8, c=rnd.choice(['#c3170d', '#f2ead6', '#1d2b5a']))
            npcs.append(('worker_chef', F.p([(a + b) / 2, .02, z0 + .5]), F.yaw, 'idle')); 
            for q in np.arange(a + .5, b - .3, .75):
                if rnd.random() < .5: npcs.append((rnd.choice(NP), F.p([q, .21, z0 + 1.55]), F.yaw + math.pi, 'sit'))
        elif fr == 'lattice':
            for q in np.arange(a + .8, b - .6, 1.7): put(F, 'table_round', q, 0, -1.6, s=.8, solid=False); lathe(F.at(q + .1, .6, -1.55), [(.045, 0), (.05, .13), (.05, .16)], 7, c='#ffb81f'); put(F, 'chair_wood', q - .75, 0, -1.6, 90, solid=False); put(F, 'chair_wood', q + .75, 0, -1.6, -90, solid=False); npcs.append((rnd.choice(NP), F.p([q - .72, .0, -1.6]), F.yaw + math.pi / 2, 'sit'))
        elif fr == 'case':
            put(F, 'shop_bakery_case', (a + b) / 2, 0, -1.3, solid=False); npcs.append(('worker_waiter', F.p([(a + b) / 2, .02, -2.]), F.yaw, 'idle'))
        elif kind == 'records':
            for q in np.arange(a + .5, b - .4, 1.1): put(F, 'stage_vinyl_crate', q, .55, -1.1, solid=False); box(F, (q - .4, 0, -1.4), (q + .4, .55, -.8), mat='wood', c='#6a4426')
        elif kind == 'mart':
            for q in np.arange(a + .7, b - .5, 1.4): gondola(F, q, 0, -1.4)
        else:
            for q in np.arange(a + .7, b - .5, 1.6): put(F, 'table_round', q, 0, -1.1, s=.8, solid=False); put(F, 'chair_wood', q, 0, -1.75, 0, solid=False)
    else:  # open front you can lean into
        collide(F, a, b, z0, -1.0)
        if fr == 'goods':
            for i, q in enumerate(np.arange(a + .6, b - .4, 1.15)): gondola(F, q, .02, -1.7); box(F, (q - .45, .02, -.80), (q + .45, .34, -.34), c='#d8d6cf', faces='lrftk'.replace('k', '')); quad(F, (q - .45, .34, -.34), (.9, 0, 0), (0, .52, -.40), item='shelf_goods', e=.22, light=0, refl=False, sub=.5, crop=(.12 * (i % 4), .22, .12 * (i % 4) + .34, .60)); box(F, (q - .47, .02, -.80), (q - .45, .86, -.34), c='#c8c6be'); box(F, (q + .45, .02, -.80), (q + .47, .86, -.34), c='#c8c6be'); quad(F, (q - .45, .26, -.335), (.9, 0, 0), (0, .07, 0), c=['#c0281e', '#1f7a3c', '#1d4f9a'][i % 3], e=.05); collide(F, q - .47, q + .47, -.8, -.34, 0, .9)
        elif fr == 'books':
            for q in np.arange(a + .7, b - .5, 1.3): box(F, (q - .55, .02, -1.0), (q + .55, .7, -.4), mat='wood', c='#7a5230'); [put(F, 'decor_books_stack', q + k * .35, .7, -.7, rnd.uniform(-20, 20), solid=False) for k in (-1, 0, 1)]
            put(F, 'chair_wood', a + .7, 0, -1.7, 20, solid=False); npcs.append(('npc_man_old', F.p([a + .7, 0, -1.7]), F.yaw + .35, 'sit'))
        elif fr == 'clothes':
            for i, q in enumerate(np.arange(a + .8, b - .6, 1.7)): put(F, 'shop_clothes_rack', q, 0, -1.1, 90 if i % 2 else 0, solid=False)
            put(F, 'shop_mannequin', b - .5, 0, -.5, solid=False); put(F, 'shop_shoe_wall', (a + b) / 2, .4, z0 + .15, solid=False)
        elif fr == 'flowers':
            for q in np.arange(a + .9, b - .6, 1.8): put(F, 'shop_flower_stand', q, 0, -.8, solid=False)
            put(F, 'decor_plant_pot', a + .3, 0, -1.8, solid=False); put(F, 'plant_leafy_monstera', b - .5, 0, -1.9, s=.8, solid=False); npcs.append(('npc_woman_casual', F.p([(a + b) / 2, .02, -1.9]), F.yaw, 'idle'))
        elif fr == 'claw':
            for i, q in enumerate(np.arange(a + .6, b - .3, 1.15)): put(F, ['cabinet_claw', 'cabinet_blue', 'cabinet_claw', 'cabinet_purple'][i % 4], q, 0, -.95, solid=False, em=3)
        elif fr == 'laundry':
            for q in np.arange(a + .5, b - .3, .85): put(F, 'bath_washing_machine', q, 0, z0 + .5, solid=False); put(F, 'bath_dryer', q, .95, z0 + .5, solid=False)
            put(F, 'street_bench', (a + b) / 2, 0, -.9, 0, .8, solid=False)
        elif fr == 'stall':
            box(F, (a, 0, -.9), (b, 1.0, -.35), mat='wood', c='#b8342a', faces='ftlr'); [put(F, rnd.choice(['meal_sushi_set', 'meal_noodles_box']), q, 1.0, -.6, solid=False) for q in np.arange(a + .4, b - .2, .6)]; npcs.append(('worker_chef', F.p([(a + b) / 2, .02, -1.4]), F.yaw, 'idle'))
        elif fr == 'fruit':
            for i, q in enumerate(np.arange(a + .7, b - .5, 1.35)): put(F, ['shop_produce_apples', 'shop_produce_oranges', 'shop_produce_lettuce', 'shop_produce_carrots'][i % 4], q, 0, -.7, solid=False)
            npcs.append(('npc_woman_old', F.p([b - .6, .02, -1.7]), F.yaw, 'idle'))
    if K.get('lan'):
        for q in (x0 + .32, x1 - .32): lantern(F, q, 1.75, .32, K['lan'], light=1.4)
    if sign: fascia(F, x0 + .05, x1 - .05, 2.68, sign)
def shutter(F, x0, x1, graf=None, sign=None, fh=2.6):
    w = x1 - x0; wall(F, (x0, 0), (x1, 0), 0, GH, [(.15, w - .15, 0, fh)], reveal=.12, mat='plaster', c=.4, solid=False); collide(F, x0, x1, -.2, 0); quad(F, (x0 + .15, 0, -.12), (w - .3, 0, 0), (0, fh, 0), mat='shutter', c=.55)
    if graf: ww = min(w - .6, 2.4); quad(F, (x0 + w / 2 - ww / 2, .4, -.115), (ww, 0, 0), (0, ww * .75, 0), item=graf)
    if sign: fascia(F, x0 + .05, x1 - .05, 2.66, sign, e=.25)
def blank(F, x0, x1, mat='plaster', c=.45, stuff=True):
    wall(F, (x0, 0), (x1, 0), 0, GH, mat=mat, c=c); w = x1 - x0
    if stuff:
        pipe(F, x0 + .2, 0, GH, r=.05, c=.4); 
        if w > 1.6: put(F, rnd.choice(['street_vending', 'street_vending', 'shop_atm']), x0 + w / 2, 0, .48, solid=True, em=3, light=1.4)
def upstairs(F, x0, x1, style='plain', sign=None, door_item='door_steel', stand=None, trim=None, lan=None, side=None, dy=GH, menu=None, down=False, b1=None, w=None, item=None, noren_item=None):
    """Doorway onto a flight of stairs (up by default, down when down=True) with the clutter that surrounds it."""
    W = x1 - x0; w = w or min(1.35, W - .3); a = x0 + (W - w) / 2 if W < 2.2 else x0 + .25; b = a + w; fh = 2.45
    wall(F, (x0, 0), (x1, 0), 0, GH, [(a - x0, b - x0, 0, fh)], reveal=.0, mat='plaster', c='#3a3430' if style in ('red', 'neon', 'wood') else .5)
    r = stairs(F, a, b, -3.3 if down else dy, style, door_item=door_item, side=side, fh=fh, item=item)
    entrance_trim(F, a, b, trim or {'red': '#8a1a0e', 'neon': '#120a1a', 'blue': '#1a2a5a', 'wood': '#3a2212'}.get(style, '#8a8a86'), fh)
    if sign: fascia(F, max(x0, a - .4), min(x1, b + .4), 2.66, sign)
    if lan: lantern(F, b + .28, 1.62, .3, lan, r=.27, h=.68, e=1.7, light=1.6)
    if noren_item: noren(F, a, b, 2.36, .06, noren_item, h=.45)
    if menu and x1 - b > .9: q = b + .22; quad(F, (q, 1.15, .05), (min(1.1, x1 - q - .1), 0, 0), (0, min(1.1, x1 - q - .1) * .66, 0), item=menu, e=.3, light=0, refl=False); bulb(F, q + .5, 2.15, .3, power=.35, cord=.1)
    if stand: standsign(F, a - .1 if a - x0 > .5 else x1 + .05, .55, stand)
    if style in ('neon', 'blue'):
        c = STY[style]['light']
        for p, q in (((a - .04, .05, .13), (a - .04, fh, .13)), ((b + .04, .05, .13), (b + .04, fh, .13)), ((a - .04, fh + .02, .13), (b + .04, fh + .02, .13))): strip(F, p, q, c, 4.)
    return r
NP = ['npc_man_suit', 'npc_man_casual', 'npc_man_hoodie', 'npc_woman_casual', 'npc_woman_suit', 'npc_woman_winter', 'npc_woman_sporty', 'npc_man_big', 'npc_man_old', 'npc_woman_dress', 'npc_student_boy', 'npc_man_punk']
# ---------- upper floors
RK = {k: [i for i, r in enumerate(ROOMS) if r['k'] in k] for k in ('s', 'f', 'o', 'h', 'of', 'sf', 'sfo', 'ho')}; USE = dict(punch='ho', ribbon='of', curtain='sfo', tenant='sf', balcony='h')
def window(F, x, y, w, h, z=-.14, lit=None, low=False, use='ho', room=None, e=None):
    """A pane with a photographed room behind it; the window shader adds depth, curtains, frame and reflections."""
    on = rnd.random() < .6 if lit is None else lit; r = rnd.choice(RK[use]) if room is None else room; e = (rnd.uniform(.55, 1.5) if on else rnd.uniform(.012, .04)) if e is None else e; t = np.array(rnd.choice([(1.12, 1., .8), (1.06, 1., .88), (1., 1., 1.), (.92, 1., 1.1)])) if on else np.array([.7, .85, 1.2])
    quad(F, (x, y, z), (w, 0, 0), (0, h, 0), item=f'room{r}', e=e, ec=t, light=(.5 if F.t[1] + y < 8 and on else 0), sub=9, refl=on, grp='win', seed=rnd.random())
def facade(F, x0, x1, y0, y1, style, mat, c, tenant=None):
    w = x1 - x0; h = y1 - y0; use = USE.get(style, 'ho'); fl = rnd.random() < .66; pal = rnd.sample(RK[use], 2)
    if style == 'punch': n = max(1, round(w / 2.5)); p = w / n; hs = [(i * p + p / 2 - .75, i * p + p / 2 + .75, y0 + .9, y0 + 2.4) for i in range(n)]
    elif style == 'ribbon': n = max(1, round((w - .8) / 1.9)); p = (w - .8) / n; hs = [(.4, w - .4, y0 + 1.0, y0 + 2.55)]
    elif style == 'curtain': n = max(1, round((w - .2) / 1.7)); p = (w - .2) / n; hs = [(.1, w - .1, y0 + .45, y0 + h - .1)]
    elif style == 'tenant': n = max(1, round((w - .5) / 1.8)); p = (w - .5) / n; hs = [(.25, w - .25, y0 + 1.15, y0 + 2.6)]
    elif style == 'balcony': n = max(1, round(w / 3.2)); p = w / n; hs = [(i * p + .4, i * p + p - .4, y0 + .15, y0 + 2.25) for i in range(n)]
    else: wall(F, (x0, 0), (x1, 0), y0, y1, mat=mat, c=c, solid=False); return
    wall(F, (x0, 0), (x1, 0), y0, y1, hs, reveal=.14, mat=mat, c=c, solid=False, sub=1.6 if y0 < 5 else 3)
    if style == 'punch':
        for s0, s1, h0, h1 in hs: window(F, x0 + s0, h0, s1 - s0, h1 - h0, use=use); box(F, (x0 + s0 - .07, h0 - .07, 0), (x0 + s1 + .07, h0, .09), mat='concrete', c=np.array(col(c)) * .8, sub=3, faces='flrtd')
    elif style == 'balcony':
        for i, (s0, s1, h0, h1) in enumerate(hs):
            window(F, x0 + s0, h0, s1 - s0, h1 - h0, use=use); q0, q1 = x0 + i * p + .15, x0 + (i + 1) * p - .15; box(F, (q0, y0 - .1, 0), (q1, y0 + .05, .85), mat='concrete', c=.5, sub=3); box(F, (q0, y0 + .05, .78), (q1, y0 + 1.0, .85), mat=mat, c=np.array(col(c)) * .9, sub=3); box(F, (q0, y0 + .05, 0), (q0 + .06, y0 + 1.0, .8), c=c, sub=3, faces='lrt'); box(F, (q1 - .06, y0 + .05, 0), (q1, y0 + 1.0, .8), c=c, sub=3, faces='lrt')
            if rnd.random() < .5: put(F, 'street_ac_unit', q0 + .6, y0 + .05, .4, 0, .65, solid=False)
    else:
        s0, s1, h0, h1 = hs[0]; e0 = rnd.uniform(.6, 1.4)
        for i in range(n): on = fl if rnd.random() < .85 else not fl; window(F, x0 + s0 + i * p, h0, p, h1 - h0, use=use, lit=on, room=pal[(i // 3) % 2], e=e0 if on else None)
        if style != 'curtain': box(F, (x0 + s0, h0 - .06, 0), (x0 + s1, h0, .07), c=.22, sub=3, faces='flrtd')
        else: [box(F, (x0 + s0 + i * p - .03, h0, -.13), (x0 + s0 + i * p + .03, h1, .06), c=.16, sub=3, faces='flr') for i in range(n + 1)]
        if style == 'tenant':
            it = tenant or f'h{rnd.randrange(32)}'; hh = min(.78, (w - .3) / 6); fascia(F, x0 + .1, x1 - .1, y0 + .2, it, h=hh, t=.14, e=1.15)
STYLES = [('punch', 'tile', '#b8a88e'), ('ribbon', 'panel', '#8a9299'), ('tenant', 'tile', '#8f8f8b'), ('curtain', 'panel', '#3c4a58'), ('punch', 'brick', '#a4553c'), ('balcony', 'plaster', '#b9b1a2'), ('tenant', 'tile2', '#5c6068'), ('ribbon', 'tile2', '#7d6a5c'), ('punch', 'concrete', '#92928e'), ('tenant', 'clad', '#7f7468')]
def roof(F, W, D, H, big=None):
    quad(F, (0, H, 0), (W, 0, 0), (0, 0, -D), mat='concrete', c=.3, sub=5)
    for a, b in (((0, H, -.15), (W, H + .7, 0)), ((0, H, -D), (W, H + .7, -D + .15)), ((0, H, -D), (.15, H + .7, 0)), ((W - .15, H, -D), (W, H + .7, 0))): box(F, a, b, mat='concrete', c=.4, sub=4)
    if big: w = min(W - .6, 9); h = w / ITEM[big]['a']; x = (W - w) / 2; quad(F, (x, H + 1.3, -.5), (w, 0, 0), (0, h, 0), item=big, e=1.5, sub=3); quad(F, (x + w, H + 1.3, -.7), (-w, 0, 0), (0, h, 0), c=.1, sub=4); [box(F, (q - .06, H, -.7), (q + .06, H + 1.4 + h, -.55), c=.1, sub=4) for q in np.linspace(x + .3, x + w - .3, 4)]; glow(F.p([x + w / 2, H + 1.3 + h / 2, 0]), w * .6, np.array(ITEM[big]['m']), .14)
    elif rnd.random() < .45 and W > 6: put(F, 'street_water_tower', W * .3, H, -D * .6, s=.7, solid=False)
    if rnd.random() < .6: box(F, (W * .6, H, -D * .8), (W * .6 + 2.4, H + 2.2, -D * .8 + 2.4), mat='concrete', c=.4, sub=3)
    if rnd.random() < .5: tube(F, [(W * .8, H, -D * .5), (W * .8, H + 4, -D * .5)], .04, 4, .3)
def building(F, W, D, n, ground, st=None, left=None, right=None, back=None, blades=True, big=None, upper=None, side_upper=None, sg=None, boards=(), narrow=False, second=None, bw=.9):
    """n = number of upper floors. ground = [(fn, width, kwargs)]. left/right/back = None (hidden), 'plain' or a facade style."""
    st = st or rnd.choice(STYLES); style, mat, c = st; c = np.array(col(c)) * rnd.uniform(.85, 1.1); fixed = sum(g[1] or 0 for g in ground); free = sum(1 for g in ground if not g[1]); x = 0; out = []
    for fn, w, kw in ground: w = w or (W - fixed) / free; out.append(fn(F, x, x + w, **kw)); x += w
    H = GH + n * FH
    for i in range(n):
        y0 = GH + i * FH
        if upper and i in upper: upper[i](F, y0); continue
        facade(F, 0, W, y0, y0 + FH, style, mat, c)
        if style in ('tenant', 'ribbon', 'punch') and i == 0 and rnd.random() < .5: box(F, (0, y0 - .05, 0), (W, y0 + .06, .12), c=.3, sub=2, faces='ftd')
    for nm, G2, ww in (('left', F.at(0, 0, -D, -90), D), ('right', F.at(W, 0, 0, 90), D), ('back', F.at(W, 0, -D, 180), W)):
        s = dict(left=left, right=right, back=back)[nm]
        if s is False: continue
        if s is None: wall(G2, (0, 0), (ww, 0), 0, H, mat='concrete' if mat == 'panel' else mat, c=c * .85, sub=3.4, solid=False); collide(G2, .05, ww - .05, -.3, -.02, 0, 3); continue
        if s == 'plain' or s == 'pg': 
            wall(G2, (0, 0), (ww, 0), 0, H, mat='concrete' if mat in ('panel',) else mat, c=c * .85, sub=1.2 if narrow or s == 'pg' else 2.6, solid=False); collide(G2, 0, ww, -.3, 0, 0, 3)
        else:
            if sg and nm in sg:  # shops and stairs along this side of the building too
                fx = sum(g[1] or 0 for g in sg[nm]); fr = sum(1 for g in sg[nm] if not g[1]); q = 0
                for fn, w, kw in sg[nm]: w = w or (ww - fx) / fr; fn(G2, q, q + w, **kw); q += w
            else: wall(G2, (0, 0), (ww, 0), 0, GH, mat=mat, c=c, solid=False); collide(G2, 0, ww, -.3, 0, 0, 3)
            [(side_upper[nm][i](G2, GH + i * FH) if side_upper and i in side_upper.get(nm, {}) else facade(G2, 0, ww, GH + i * FH, GH + i * FH + FH, s, mat, c)) for i in range(n)]
    roof(F, W, D, H, big); occl.append([*F.p([W / 2, 0, -D / 2]), W / 2, D / 2, H + .7, F.yaw, *(c * .5)])
    if blades:
        for bx in ([.35] if W < 8 else [.35, W - .35]):
            if rnd.random() < .12: continue
            y = GH + .25
            while True:
                it = nextv(); h = bw / ITEM[it]['a']
                if y + h > H - .2: break
                y = blade(F, bx, y, it, w=bw) + .12
                if rnd.random() < .2: y += 1.5
    for (bx, by, w, it) in boards: board(F, bx, by, w, it)
    if narrow:
        for i in range(n):
            if rnd.random() < .7: acunit(F, rnd.uniform(.8, W - .8), GH + i * FH + .15)
        pipe(F, W - .12, 0, H, c=.3)
    return out
