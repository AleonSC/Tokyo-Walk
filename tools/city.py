"""The district: a scramble crossing, station plaza, shopping street, lantern alleys, shrine, underpass."""
import sys; sys.path.insert(0, 'tools')
import props
from parts import *
FL = GH  # height of the second floor
def seat(F, x, y, z, yaw, eye=1.12): p = F.p([x, y, z]); seats.append([*p, F.yaw + math.radians(yaw), eye])
def npc(F, who, x, y, z, yaw=0, anim='idle'): npcs.append((who, F.p([x, y, z]), F.yaw + math.radians(yaw), anim))
def glazed(F, s0, s1, y0, y1, step=1.6, z=-.07, c=.06):
    quad(F, (s0, y0, z), (s1 - s0, 0, 0), (0, y1 - y0, 0), c='#9fc4d8', grp='glass'); n = max(1, round((s1 - s0) / step))
    for i in range(n + 1): q = s0 + (s1 - s0) * i / n; box(F, (q - .025, y0, z - .04), (q + .025, y1, z + .04), c=c, sub=2)
    for q in (y0, y1 - .05): box(F, (s0, q, z - .04), (s1, q + .05, z + .04), c=c, sub=2)
def upper_windows(hs, mat, c):
    def f(F, y0): wall(F, (0, 0), (f.W, 0), y0, y0 + FH, [(a, b, y0 + h0, y0 + h1) for a, b, h0, h1 in hs], reveal=.16, mat=mat, c=c, solid=False, sub=1.4); [glazed(F, a, b, y0 + h0, y0 + h1) for a, b, h0, h1 in hs]
    return f
def fill(F, xs, zs, y, c, w): [points.append((F.p([x, y, z]), col(c) * w, .1)) for x in xs for z in zs]  # soft room light
def pendant(F, x, y, z, c='#ffc27a', power=1.0, shade='#1c1c1c'): lathe(F.at(x, y, z), [(.17, 0), (.15, .08), (.05, .2), (.03, .24)], 10, c=shade); bulb(F, x, y + .02, z, c, power, .05, .0); tube(F, [(x, y + .22, z), (x, y + .75, z)], .008, 3, .03)
# =============================================================== ground
RY = -.1
def gq(x0, x1, z0, z1, y=0, mat='slab', c=.5, holes_=()):
    rs = [(x0, x1, z0, z1)]
    for hx0, hx1, hz0, hz1 in holes_:
        out = []
        for a, b, d, e in rs:
            if hx0 >= b or hx1 <= a or hz0 >= e or hz1 <= d: out.append((a, b, d, e)); continue
            if hx0 > a: out.append((a, hx0, d, e))
            if hx1 < b: out.append((hx1, b, d, e))
            m0, m1 = max(a, hx0), min(b, hx1)
            if hz0 > d: out.append((m0, m1, d, hz0))
            if hz1 < e: out.append((m0, m1, hz1, e))
        rs = out
    for a, b, d, e in rs: quad(W0, (a, y, e), (b - a, 0, 0), (0, 0, d - e), mat=mat, c=c, grp='ground', sub=30)
PAVE, ASPH, PLZ = '#8e8a84', '#55585e', '#8a8780'
UA = (-21.2, -18.8, 15.6, 24.4); UB = (-30.2, -21.4, -11.0, -8.6)  # underpass openings (plaza, north pavement)
gq(-130, 130, -8, 8, RY, 'asphalt', ASPH); gq(-7, 7, -74, -8, RY, 'asphalt', ASPH)
gq(-130, -7, -13, -8, 0, 'paving', PAVE, [UB]); gq(7, 130, -13, -8, 0, 'paving', PAVE); gq(-130, 130, 8, 13, 0, 'paving', PAVE)
gq(-11.5, -7, -74, -13, 0, 'paving', PAVE); gq(7, 11.5, -74, -13, 0, 'paving', PAVE); gq(-26, 26, 13, 44, 0, 'slab', PLZ, [UA])
gq(-84, -11.5, -34, -28, 0, 'paving', '#7f7a76'); gq(-46, -43, -28, -13, 0, 'slab', '#6c6a66'); gq(-75, -71.8, -28, -13, 0, 'slab', '#6c6a66')
gq(11.5, 48, -33, -30.2, 0, 'slab', '#66625c'); gq(48, 64, -33, -30.2, 0, 'slab', '#66625c'); gq(36, 39, -30.2, -13, 0, 'slab', '#6c6a66'); gq(58, 61, -30.2, -13, 0, 'slab', '#6c6a66'); gq(48, 64, -52, -33, 0, 'asphalt', '#8d8574')
for x0, x1, z0, z1 in [(-26, 26, 12.9, 44), (-130, 130, 7.9, 13.1), (-130, 130, -13.1, -7.9), (-11.6, -6.9, -80, -12.9), (6.9, 11.6, -80, -12.9), (-84.1, -11.4, -34.1, -27.9), (-46.1, -42.9, -28.1, -12.9), (-75.1, -71.7, -28.1, -12.9), (11.4, 64.1, -33.1, -30.1), (35.9, 39.1, -30.3, -12.9), (57.9, 61.1, -30.3, -12.9), (48, 64, -52, -32.9)]: floor(W0, x0, x1, z0, z1, 0)
floor(W0, -130, 130, -8, 8, RY); floor(W0, -7, 7, -80, -8, RY)
holes += [UA, UB]
# branch roads behind the tower
for s in (-1, 1):
    B = T(s * 3.5, RY - .005, -60, -s * 40 + 180); quad(B, (-7, 0, 46), (14, 0, 0), (0, 0, -46), mat='asphalt', c=ASPH, grp='ground', sub=30); quad(B, (-13, .09, 46), (26, 0, 0), (0, 0, -40), mat='paving', c=PAVE, grp='ground', sub=30) if False else None
[quad(W0, (a, -.03, d), (b - a, 0, 0), (0, 0, c - d), mat='asphalt', c='#3a3b3e', grp='ground', sub=60) for a, b, c, d in ((-130, -84, -130, -13), (-84, -21.5, -130, -44.1), (20.5, 48, -130, -41.9), (48, 130, -130, -52.05), (64, 130, -52.05, -30.2), (84, 130, -30.2, -13), (-130, -84, 13, 23), (86, 130, 13, 23), (-130, -35, 23, 130), (35, 130, 23, 130), (-35, 35, 47.9, 130), (-21.5, -11.5, -61, -43), (20.4, 20.6, -52, -41))]
for a, b, c in ((-130, -7, -13), (7, 130, -13), (-130, 130, 13), (-84, -11.5, -34), (-84, -11.5, -28), (11.5, 64, -33), (11.5, 64, -30.2), (-26, 26, 44), (48, 64, -52)): quad(W0, (a, -.004, c + .16), (b - a, 0, 0), (0, 0, -.32), c=.12, sub=60)  # seals the joint between ground and buildings
for a, b, c in ((-74, -13, -11.5), (-74, -13, 11.5), (13, 44, -26), (13, 44, 26), (-28, -13, -46), (-28, -13, -43), (-28, -13, -75), (-28, -13, -71.8), (-30.2, -13, 36), (-30.2, -13, 39), (-30.2, -13, 58), (-30.2, -13, 61), (-52, -33, 48), (-52, -33, 64)): quad(W0, (c - .16, -.004, b), (.32, 0, 0), (0, 0, a - b), c=.12, sub=60)
gq(-60, 60, -130, -74, -.12, 'asphalt', '#3a3c40')
# paint
WP = .62; y = RY + .008
def paint(F, x0, x1, z0, z1, c=WP, y=y): quad(F, (x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), mat='asphalt', c=c, grp='ground', sub=30)
for x in np.arange(-128, 128, 9):
    if abs(x + 2) > 20:
        for z in (-4.1, 4.1): paint(W0, x, x + 4, z - .07, z + .07)
for a, b in ((-128, -16), (16, 128)): paint(W0, a, b, -.16, -.04, '#c8a02a'); paint(W0, a, b, .04, .16, '#c8a02a')
for z in np.arange(-72, -17, 8): paint(W0, -.07, .07, z, z + 3.6)
paint(W0, -16.6, -16.1, -7.8, 0); paint(W0, 16.1, 16.6, 0, 7.8); paint(W0, 0, 6.8, -16.7, -16.2)
def zebra(F, W, L, gap=.9): [paint(F, -W / 2, W / 2, q, q + .45) for q in np.arange(-L / 2 + .2, L / 2 - .3, gap)]
zebra(T(-12.4, 0, 0), 5, 16); zebra(T(12.4, 0, 0), 5, 16); zebra(T(0, 0, -12, 90), 5, 14)
for yw in (45, -45): zebra(T(0, .003, -.4, yw), 4.6, 17.5)
for x, z, yw in ((-44.5, -14.6, 0), (37.5, -14.6, 0), (59.5, -14.6, 0)): quad(T(x, .008, z, yw), (-.6, 0, 1.2), (1.2, 0, 0), (0, 0, -2.4), item='tomare', c=.8, grp='ground', sub=30)
TY = '#c79a1a'
def tact(x0, x1, z0, z1): quad(W0, (x0, .006, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), mat='tactile', c=TY, grp='ground', sub=30)
for a, b in ((-84, -31), (-21, -9), (9, 84)): tact(a, b, -11.6, -11.3)
tact(-84, 84, 11.3, 11.6); tact(-.15, .15, 11.6, 43); tact(-9.7, -9.4, -58, -13); tact(9.4, 9.7, -58, -13)
for x0, x1, z0, z1 in ((-15, -9.8, 8.2, 8.8), (9.8, 15, 8.2, 8.8), (-15, -9.8, -8.8, -8.2), (9.8, 15, -8.8, -8.2), (-7.8, -7.2, -14.5, -9.6), (7.2, 7.8, -14.5, -9.6)): tact(x0, x1, z0, z1)
# kerbs
def kerb(x0, z0, x1, z1): L = math.hypot(x1 - x0, z1 - z0); F = T(x0, 0, z0, math.degrees(math.atan2(-(z1 - z0), x1 - x0))); quad(F, (0, RY, 0), (L, 0, 0), (0, -RY + .012, 0), mat='concrete', c=.55, sub=2.5); quad(F, (0, .012, 0), (L, 0, 0), (0, 0, -.18), mat='concrete', c=.62, sub=2.5)
kerb(-130, -8, -7, -8); kerb(7, -8, 130, -8); kerb(130, 8, -130, 8); kerb(-7, -8, -7, -74); kerb(7, -74, 7, -8)
def rail(x0, z0, x1, z1):  # white pipe guard rail
    L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 2.2)); d = np.array([x1 - x0, 0, z1 - z0]) / L; o = np.array([x0, 0, z0])
    for i in range(n): a = o + d * (i * L / n + .06); b = o + d * ((i + 1) * L / n - .06); up = np.array([0, 1, 0]); tube(W0, [a, a + up * .68, a + up * .76 + d * .1, b + up * .76 - d * .1, b + up * .68, b], .03, 5, .72); tube(W0, [a + up * .42, b + up * .42], .022, 4, .72)
    F = T(x0, 0, z0, math.degrees(math.atan2(-(z1 - z0), x1 - x0))); collide(F, 0, L, -.08, .08, 0, .9)
for a, b in ((-83, -47.5), (-41.5, -31.5)): rail(a, -8.35, b, -8.35)
for a, b in ((-83, -56), (-50, -17), (17, 83)): rail(a, 8.35, b, 8.35)
for a, b in ((17, 35.5), (39.5, 57.5), (61.5, 83)): rail(a, -8.35, b, -8.35)
for x in (-7.35, 7.35): rail(x, -16.5, x, -28); rail(x, -36, x, -60)
# =============================================================== north side of the avenue, west half
S, N_, E_, W_ = 0, 180, 90, -90
up_, sh, st_, bl = upstairs, shop, shutter, blank
building(T(-84, 0, -13, S), 9, 8, 5, [(sh, 5.2, dict(kind='laundry', sign='h28')), (up_, None, dict(style='tile', sign='h17', door_item='door_glass', stand='stand4'))], left='plain', right='pg')
building(T(-71.8, 0, -13, S), 11.8, 8, 7, [(up_, 2.3, dict(style='concrete', sign='h9', item='direct0')), (sh, None, dict(kind='books', sign='h9')), (sh, 4.4, dict(kind='bakery', sign='h25'))], left='pg', big='b_shoe')
building(T(-60, 0, -13, S), 7, 8, 6, [(sh, 4.6, dict(kind='sushi', sign='h6')), (up_, None, dict(style='neon', down=True, sign='h15', door_item='door_neon', stand='stand3'))])
building(T(-36, 0, -13, S), 6.5, 8, 8, [(up_, 2.2, dict(style='red', sign='h14', door_item='door_wood', lan='lan2')), (sh, None, dict(kind='soba', sign='h13'))], st=('tenant', 'panel', '#4a4e55'), big='b_beer')
# ---- alley A1: lots facing the alley, their south ends on the avenue
building(T(-46, 0, -13, E_), 7.5, 7, 4, [(up_, 2.1, dict(style='wood', down=True, sign='h15', door_item='door_wood', lan='lan4', stand='stand1')), (sh, None, dict(kind='izakaya', sign='h1'))], narrow=True, left='punch', right='punch', bw=.55, st=('punch', 'plaster', '#8a7a68'), sg=dict(left=[(bl, 3.6, {}), (bl, None, dict(stuff=False))]))
# =============================================================== corner building with the upstairs cafe
C = T(-29.5, 0, -13, S); cafe_hs = [(1.9, 17.7, .5, 2.75)]
fS = upper_windows(cafe_hs, 'panel', '#2c3138'); fS.W = 18; fE = upper_windows([(.3, 8.9, .5, 2.75)], 'panel', '#2c3138'); fE.W = 15
r = building(C, 18, 15, 8, [(up_, 2.4, dict(style='wood', side='r', sign='h3', door_item=None, stand='stand2', menu=None)), (sh, 7.6, dict(kind='drug', sign='h5')), (sh, None, dict(kind='clothes', sign='h23'))], st=('curtain', 'panel', '#2c3138'), right='curtain', back='tenant', upper={0: fS}, side_upper={'right': {0: fE}}, blades=False, sg=dict(
    right=[(st_, 3.0, dict(graf='graf0')), (sh, 4.4, dict(kind='bakery', sign='h30')), (up_, 2.4, dict(style='blue', down=True, sign='h14', door_item='door_neon')), (st_, None, dict(sign='h21')), (bl, 2.9, {})],
    back=[(bl, 3.0, {}), (sh, 4.2, dict(kind='takoyaki', sign='h16')), (up_, 2.3, dict(style='red', down=True, sign='h12', door_item='door_wood', lan='lan2')), (sh, 4.9, dict(kind='flowers', sign='h11')), (st_, None, dict(graf='graf1', sign='h28'))]))[0]
x0, x1, z0, z1 = r['x1'] + .1, 17.75, -9.2, -.22; h0, h1 = FL, FL + 2.95
room(C, x0, x1, z0, z1, h0, h1, 'plaster', '#8a6a4c', 'wood', '#7a5030', 'white', '#4a3a30', front=[(x1 - 17.7, x1 - 1.9, h0 + .5, h0 + 2.75)], right=[(-9.2 * -1 - 8.9, 9.2 - .3, h0 + .5, h0 + 2.75)], left=[(z1 - r['ze'] + .1, z1 - r['ze'] + 1.0, h0, h0 + 2.05)])
box(C, (x0 + .5, h0 + .98, -.62), (x1 - .1, h0 + 1.03, -.28), mat='wood', c='#a9713e'); box(C, (x1 - .45, h0 + .98, -8.9), (x1 - .08, h0 + 1.03, -.62), mat='wood', c='#a9713e'); collide(C, x0 + .5, x1, -.62, -.2, h0, h0 + 1); collide(C, x1 - .45, x1, -8.9, -.5, h0, h0 + 1)
for i, q in enumerate(np.arange(x0 + 1.1, x1 - 1, 1.15)):
    put(C, 'chair_bar_stool', q, h0, -.95, solid=False); 
    if i in (2, 7, 8): npc(C, NP[i], q, h0 + .29, -.92, 0, 'sit'); put(C, 'drink_coffee_paper', q, h0 + 1.03, -.45, solid=False)
    else: seat(C, q, h0, -.92, 180, 1.32)
for i, q in enumerate(np.arange(-8.2, -1.4, 1.2)): put(C, 'chair_bar_stool', x1 - .78, h0, q, solid=False); seat(C, x1 - .75, h0, q, -90, 1.32) if i % 2 else npc(C, NP[(i * 3 + 1) % 12], x1 - .75, h0 + .29, q, 90, 'sit')
box(C, (x0 + 4.2, h0, -8.0), (x0 + 10.4, h0 + 1.05, -7.35), mat='wood', c='#5a3820'); box(C, (x0 + 4.1, h0 + 1.05, -8.1), (x0 + 10.5, h0 + 1.1, -7.25), mat='wood', c='#b98450'); collide(C, x0 + 4.1, x0 + 10.5, -9.2, -7.25, h0, h0 + 2)
for k in range(2): quad(C, (x0 + 4.4 + k * 3, h0 + 1.2, -9.14), (2.9, 0, 0), (0, 1.45, 0), item='shelf_bottle', e=.35, light=0)
put(C, 'shop_cash_register', x0 + 9.7, h0 + 1.1, -7.7, solid=False, s=.8); put(C, 'shop_bakery_case', x0 + 2.9, h0, -7.7, s=.85); npc(C, 'worker_waiter', x0 + 7, h0, -8.55); quad(C, (x0 + 1.2, h0 + 1.2, -9.14), (1.9, 0, 0), (0, 1.27, 0), item='chalk1', e=.45, light=0)
for i, (q, w) in enumerate(((4.2, -3.2), (7.4, -4.6), (10.2, -3.2), (13.2, -4.8))):
    put(C, 'table_round', q, h0, w, solid=True, s=.85); put(C, 'chair_wood', q - .8, h0, w, 90, solid=False); put(C, 'chair_wood', q + .8, h0, w, -90, solid=False); put(C, 'drink_coffee_cup', q + .2, h0 + .66, w, solid=False)
    pendant(C, q, h0 + 1.95, w, power=1.3)
    if i % 2 == 0: npc(C, NP[i + 4], q - .76, h0, w, 90, 'sit')
    seat(C, q + .78, h0, w, 90)
for q in np.arange(x0 + 5, x0 + 10.5, 1.3): pendant(C, q, h0 + 1.95, -7.6, power=.9)
put(C, 'plant_leafy_monstera', x0 + .6, h0, -1.4, s=.9); put(C, 'decor_plant_pot', x1 - .8, h0, -9.0 + .5); put(C, 'storage_shelf_books', x0 + 12.6, h0, -8.9, solid=True)
sounds.append(('cafe', *C.p([9, h0 + 1.5, -5])))
fill(C, (5.5, 10, 14.5), (-2.6, -6.4), h0 + 2.5, '#ffcf9a', 5.5)
# big screen on this building and the tall banner beside it
def screen(path, y0, H, copies, idx):
    p = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = d[-1]; k = len(p); P = np.concatenate([np.c_[p[:, 0], np.full(k, y), p[:, 1]] for y in (y0, y0 + H)]); uv = np.concatenate([np.c_[d / L * copies, np.full(k, v)] for v in (1, 0)]); I = []
    for i in range(k - 1): I += [i, i + 1, k + i + 1, i, k + i + 1, k + i]
    t = np.diff(p, axis=0); n = np.c_[-t[:, 1], np.zeros(k - 1), t[:, 0]]; G['screen'].add(P, np.tile([0, 0, 1.], (2 * k, 1)), uv, np.ones((2 * k, 3)), np.ones((2 * k, 3)), np.full(2 * k, idx), I)
    for i in range(k - 1): U = np.array([t[i, 0], 0, t[i, 1]]); V = np.array([0, H, 0.]); nn = np.cross(U, V); nn /= np.linalg.norm(nn); rects.append((P[i], U, V, nn, np.array([.62, .42, .52]) * 1.25))
    m = p.mean(0); glow([m[0], y0 + H / 2, m[1]], L * .5, (.6, .4, .5), .12)
z = -12.6; screen([(-27, z), (-15, z)], 11.4, 6, 2, 0); box(W0, (-27.2, 11.2, -13), (-14.8, 17.6, z - .02), c=.05, sub=4, faces='flrtd')
board(C, 15.3, 8.2, 2.35, 'b_tall1', e=1.2); fascia(C, .3, 14.6, 6.75, 'h26', h=1.25, e=1.3); E2 = C.at(18, 0, 0, 90); board(E2, 1, 7.4, 2.9, 'b_tall0', e=1.2); board(E2, 5, 9, 6, 'b_koi', e=1.15); fascia(E2, .3, 9, 6.75, 'h16', h=.95)
# =============================================================== shopping street, south side (facing north at z=-28)
b = lambda x1, *a, **k: building(T(x1, 0, -28, N_), *a, **k)
b(-75, 9, 7, 4, [(sh, None, dict(kind='fruit', sign='h24')), (up_, 2.4, dict(style='tile', sign='h22', door_item='door_glass'))], left='pg')
b(-60, 11.8, 7, 5, [(sh, 5, dict(kind='game', sign='h4')), (up_, 2.3, dict(style='blue', down=True, sign='h14', door_item='door_neon')), (sh, None, dict(kind='cafe', sign='h31'))], right='pg')
b(-53, 7, 7, 6, [(up_, 2.4, dict(style='red', sign='h12', door_item='door_wood', lan='lan3', menu=None)), (sh, None, dict(kind='ramen', sign='h0'))])
b(-46, 7, 7.5, 4, [(sh, None, dict(kind='takoyaki', sign='h16')), (st_, 2.4, dict(graf='graf1'))], left='pg', narrow=True)
b(-36, 7, 7, 5, [(sh, 4.6, dict(kind='flowers', sign='h11')), (up_, None, dict(style='plain', sign='h17', door_item='door_glass', stand='stand1'))], right='pg', narrow=True)
# record shop upstairs (enterable)
R = T(-29.5, 0, -28, N_); hsR = upper_windows([(1.9, 6.2, .6, 2.5)], 'brick', '#8a4632'); hsR.W = 6.5
r = building(R, 6.5, 7.6, 4, [(up_, 2.0, dict(style='plain', side='r', sign=None, stand='stand4', trim='#1c2a36')), (sh, None, dict(kind='records', sign='h10'))], st=('punch', 'brick', '#8a4632'), upper={0: hsR})[0]
x0, x1, z0, z1 = r['x1'] + .1, 6.35, -7.4, -.22; h0 = FL
room(R, x0, x1, z0, z1, h0, h0 + 2.9, 'brick', '#7a4a3a', 'wood', '#5a3c28', 'white', '#2c2624', front=[(x1 - 6.2, x1 - 1.9, h0 + .6, h0 + 2.5)], left=[(z1 - r['ze'] + .1, z1 - r['ze'] + 1.0, h0, h0 + 2.05)])
for q in (-2.2, -3.6, -5.0): box(R, (3.1, h0, q - .35), (4.9, h0 + .75, q + .35), mat='wood', c='#8a5c34'); collide(R, 3.1, 4.9, q - .35, q + .35, h0, h0 + 1); [put(R, 'stage_vinyl_crate', 3.5 + k * .5, h0 + .75, q, solid=False) for k in range(3)]
quad(R, (x1 - .02, h0 + .5, -.9 - 2.6 * 1), (0, 0, 2.6), (0, 1.3, 0), item='shelf_records', e=.35, light=0) if False else None
for k in range(2): quad(R, (x1 - .03, h0 + .9, -1.0 - k * 2.9), (0, 0, -2.8), (0, 1.4, 0), item='shelf_records', e=.4, light=0) if False else quad(R, (x1 - .03, h0 + .9, -3.8 - k * 2.9), (0, 0, 2.8), (0, 1.4, 0), item='shelf_records', e=.4, light=0) if False else None
wL = -1; quad(R, (x1 - .03, h0 + .9, -1.0), (0, 0, -2.8), (0, 1.4, 0), item='shelf_records', e=.4, light=0) if False else None
for k in range(2): quad(R.at(x1 - .03, 0, -4.0 - k * 2.9 + 0, -90), (0, h0 + .9, 0), (2.8, 0, 0), (0, 1.4, 0), item='shelf_records', e=.4, light=0)
quad(R, (x0 + .8, h0 + 1.0, z0 + .03), (2.6, 0, 0), (0, 1.3, 0), item='shelf_records', e=.4, light=0); put(R, 'stage_turntable', 2.6, h0 + .75, -6.6, solid=False); box(R, (2.0, h0, -7.0), (3.4, h0 + .75, -6.3), mat='wood', c='#5a3a22'); npc(R, 'npc_man_punk', 2.7, h0, -7.0 - .05, 0); put(R, 'chair_armchair_brown', 2.35, h0, -1.0, 180, solid=True); seat(R, 2.35, h0, -1.05, 0, 1.05)
strip(R, (2.0, h0 + 2.6, z0 + .05), (6.2, h0 + 2.6, z0 + .05), '#ff5ab0', 3.5); strip(R, (x1 - .05, h0 + 2.6, -.4), (x1 - .05, h0 + 2.6, -7.3), '#3ad0ff', 3.0)
for q in (-2.2, -3.6, -5.0): pendant(R, 4.0, h0 + 2.05, q, power=1.0)
sounds.append(('records', *R.p([3, h0 + 1.4, -6.4])))
fill(R, (4.2,), (-1.8, -4, -6.2), h0 + 2.5, '#ffd9b0', 3.6)
# =============================================================== shopping street, north side (facing south at z=-34)
b = lambda x0, *a, **k: building(T(x0, 0, -34, S), *a, **k)
b(-84, 14, 9, 5, [(sh, 5.5, dict(kind='mart', sign='h2')), (up_, 2.3, dict(style='concrete', sign='h8', door_item='door_steel')), (sh, None, dict(kind='izakaya', sign='h19'))], left='plain', big='b_train')
b(-70, 10, 9, 6, [(sh, 4.4, dict(kind='bakery', sign='h30')), (up_, 2.2, dict(style='red', sign='h18', lan='lan4', door_item='door_wood')), (st_, None, dict(graf='graf0', sign='h21'))])
b(-60, 10, 9, 5, [(up_, 2.6, dict(style='blue', sign='h14', door_item='door_neon', stand='stand5')), (sh, None, dict(kind='sushi', sign='h29'))])
# arcade in the basement (enterable)
A = T(-50, 0, -34, S); r = building(A, 14, 10, 6, [(sh, 4.6, dict(kind='game', sign='h7')), (up_, 3.2, dict(style='blue', down=True, side='r', sign='h4', w=1.9, stand=None)), (sh, None, dict(kind='clothes', sign='h22'))], st=('ribbon', 'panel', '#2a3350'), big='b_cola')[1]
x0, x1, z0, z1, h0 = r['x1'] + .1, 13.8, -9.8, -.4, -3.3
room(A, x0, x1, z0, z1, h0, h0 + 2.75, 'white', '#241a4a', 'carpet', '#3a2a7a', 'white', '#14102a', left=[(z1 - r['ze'] + .1, z1 - r['ze'] + 1.0, h0, h0 + 2.05)])
for i, q in enumerate(np.arange(x0 + .9, x1 - .4, 1.05)): put(A, ['cabinet_blue', 'cabinet_red', 'cabinet_purple'][i % 3], q, h0, z0 + .55, em=4); 
for i, q in enumerate((-1.3, -2.7, -4.1)): put(A, ['cabinet_claw', 'cabinet_claw', 'cabinet_coin_pusher'][i], x1 - .7, h0, q, -90, em=4)
put(A, 'cabinet_racing', x0 + 1.0, h0, -1.5, 90, em=4); put(A, 'cabinet_racing', x0 + 1.0, h0, -2.8, 90, em=4); put(A, 'cabinet_air_hockey', x0 + 3.2, h0, -4.6, 0, em=3); put(A, 'cabinet_dance', x1 - 1.0, h0, -6.6, -90, em=4); put(A, 'cabinet_pinball', x0 + 3.0, h0, -1.4, 180, em=4); put(A, 'cabinet_change', x0 + 4.3, h0, -.8, 180, em=4); put(A, 'street_vending', x0 + 5.3, h0, -.95, 180, em=3)
for q in (-2.0, -4.6, -7.2): strip(A, (x0 + .3, h0 + 2.68, q), (x1 - .3, h0 + 2.68, q), ['#ff4fc8', '#46d8ff', '#a05aff'][int(-q) % 3], 4.5)
strip(A, (x0 + .05, h0 + .1, z0 + .06), (x1, h0 + .1, z0 + .06), '#46d8ff', 3.); npc(A, 'npc_student_boy', x0 + 1.95, h0, z0 + 1.35, 180); npc(A, 'npc_man_hoodie', x1 - 1.7, h0, -2.7, 90); npc(A, 'npc_woman_casual', x0 + 5.1, h0, z0 + 1.35, 180)
quad(A, (x0 + 1, h0 + 1.9, z0 + .04), (4, 0, 0), (0, .66, 0), item='h4', e=1.4); sounds.append(('arcade', *A.p([x0 + 3, h0 + 1.2, -5])))
fill(A, (x0 + 1.4, x0 + 4.2), (-1.8, -4.6, -7.4), h0 + 2.4, '#8a7aff', 3.2); fill(A, (x1 - .9,), (-3, -6.4), h0 + 2.3, '#ff7ad0', 2.2)
b(-36, 14, 9, 7, [(sh, 5, dict(kind='flowers', sign='h11') if False else dict(kind='cafe', sign='h3')), (up_, 2.3, dict(style='neon', sign='h15', door_item='door_neon', stand='stand3')), (sh, None, dict(kind='drug', sign='h8'))], st=('tenant', 'tile', '#8f8f8b'))
b(-22, 10.5, 9, 8, [(sh, 5.6, dict(kind='clothes', sign='h26')), (up_, None, dict(style='tile', sign='h21', item='direct1', door_item='door_glass'))], right='ribbon', st=('ribbon', 'panel', '#8a9299'), big='b_moon', sg=dict(right=[(sh, 4.4, dict(kind='flowers', sign='h11')), (sh, None, dict(kind='game', sign='h4'))]))
building(T(-84, 0, -28, E_) if False else T(-84, 0, -28, E_), 6, 6, 4, [(st_, None, dict(graf='graf1', sign=None))], st=('punch', 'tile', '#6d5a4c'), blades=False, boards=[(.8, 4.2, 4.4, 'b_train')])
# dark curved lamp posts with little hanging signs, as in Tokyo's shopping streets
def arcpost(x, z, side, item): F = T(x, 0, z, 0 if side > 0 else 180); a = np.linspace(0, math.pi / 2, 7); pts = [(0, 0, 0), (0, 3.2, 0)] + [(0, 3.2 + math.sin(t) * .9, .9 - math.cos(t) * .9) for t in a[1:]] + [(0, 4.1, 1.5)]; tube(F, pts, .07, 6, '#1d2024'); box(F, (-.12, 0, -.12), (.12, .5, .12), c='#1d2024'); box(F, (-.16, 3.96, 1.1), (.16, 4.04, 1.75), c=WARM, e=6, refl=False); points.append((F.p([0, 3.85, 1.45]), col(WARM) * 5.5, .1)); glow(F.p([0, 3.95, 1.45]), 1.0, WARM, .55); quad(F, (.05, 2.75, .12), (0, 0, .7) if False else (0, 0, .7), (0, .36, 0), item=item, e=1.2, flip=False) if False else blade(F, 0, 2.5, item, w=.42, z0=.1, t=.1, e=1.2); collide(F, -.12, .12, -.12, .12, 0, 3)
for i, x in enumerate(np.arange(-80, -14, 9.5)): arcpost(x, -33.6 if i % 2 == 0 else -28.4, 1 if i % 2 == 0 else -1, ['n0', 'v10', 'n7', 'v17'][i % 4])
# entrance arch
F = T(-12.2, 0, -31, 90)
for s in (-1, 1): box(F, (s * 2.75 - .12, 0, -.12), (s * 2.75 + .12, 5.1, .12), c='#0d2a6b')
box(F, (-3, 4.2, -.14), (3, 5.2, .14), c='#0d2a6b', faces='lrtd'); quad(F, (-3, 4.2, .15), (6, 0, 0), (0, .945, 0), item='arch', e=1.7); quad(F, (3, 4.2, -.15), (-6, 0, 0), (0, .945, 0), item='arch', e=1.7); glow(F.p([0, 4.7, 0]), 3.4, '#ff9ad0', .25)
for s in (-1, 1): strip(F, (s * 2.75, .4, .15), (s * 2.75, 4.1, .15), '#ff5ab0', 3.5)
# =============================================================== alley A1 east lots
r = building(T(-43, 0, -21, W_) if False else T(-43, 0, -28 + 7.1, W_), 7.9, 7, 4, [(sh, None, dict(kind='soba', sign='h13')), (up_, 2.2, dict(style='wood', sign='h27', door_item='door_wood', lan='lan3', stand='stand5'))], narrow=True, right='punch', bw=.55, st=('punch', 'plaster', '#7a6a5a'))
# alley A3 clutter
put(W0, 'street_vending', -74.55, 0, -19, 90, em=3, light=1.5); put(W0, 'street_vending', -74.55, 0, -20.2, 90, em=3, light=1.5, tint=(.6, .9, 1.4)); put(W0, 'bicycle_blue', -72.2, 0, -16, 5); put(W0, 'crate_open', -72.3, 0, -23.5, 12); put(W0, 'crate_small', -72.3, 0, -24.6, -8); put(W0, 'cat_black', -72.35, .0, -22.4, -60, solid=False); npc(W0, 'npc_man_hoodie', -73.6, 0, -19.6, -90)
# =============================================================== north-east: LED corner, minimart, lantern alley
L = T(11.5, 0, -13, S); building(L, 8.5, 9.2, 9, [(sh, 5.9, dict(kind='game', sign='h26')), (up_, None, dict(style='concrete', sign='h14', item='direct2'))], st=('curtain', 'panel', '#20262e'), left='curtain', blades=False, sg=dict(left=[(st_, 2.6, dict(graf='graf1')), (sh, 3.8, dict(kind='drug', sign='h5')), (st_, None, dict(sign='h22'))]))
a = np.linspace(0, math.pi / 2, 8); arcp = [(13.6 - 2.4 * math.sin(t), -15.1 + 2.4 * math.cos(t)) for t in a]; path = [(11.2, -21.0)] + [(x, z) for x, z in arcp[::-1]] + [(19.4, -12.7)]; screen(path, 8.6, 7.6, 2, 1); screen([(19.4, -12.7 + .001), (12, -12.7)][::-1], 20.4, 7.4, 1, 2)
box(W0, (11.3, 8.3, -21.2), (19.6, 8.6, -12.8), c=.08, sub=3); box(W0, (11.3, 16.2, -21.2), (19.6, 16.5, -12.8), c=.08, sub=3); fascia(L, .2, 8.3, 5.6, 'h20', h=1.3); LL = L.at(0, 0, -9.2, -90); fascia(LL, .3, 9, 5.6, 'h6', h=1.35); board(LL, 1.5, 21, 5.6, 'b_live')
building(T(20, 0, -30.2 + 0, N_) if False else T(20, 0, -30.2, N_), 8.5, 7.9, 6, [(sh, 4.6, dict(kind='izakaya', sign='h12')), (up_, None, dict(style='red', sign='h18', door_item='door_wood', lan='lan2'))], right='tenant', narrow=True, bw=.55, st=('tenant', 'tile', '#8f8f8b'), big='b_ramen', sg=dict(right=[(st_, 2.9, dict(graf='graf0')), (sh, None, dict(kind='fruit', sign='h24', D=2.1))]))
# walk-in shell used by the minimart and the ramen counter
def walkin(F, x0, x1, D, dx, wm, wc, fm, fc, cc, sign, lp, sill=.35, fh=2.75, frame=.08, dw=1.7):
    w = x1 - x0; wall(F, (x0, 0), (x1, 0), 0, GH, [(.15, w - .15, 0, fh)], reveal=.16, mat='panel', c=.35, solid=False); a, b = x0 + .15, x1 - .15
    room(F, a, b, -D, -.16, .02, fh, wm, wc, fm, fc, 'ceiling', cc, sides='blr')
    for s0, s1 in ((a, dx), (dx + dw, b)):
        if s1 - s0 > .2: box(F, (s0, 0, -.24), (s1, sill, -.12), c=.25, faces='ftb'); glazed(F, s0, s1, sill, fh, 1.5, -.18, frame); collide(F, s0, s1, -.26, -.1)
    glazed(F, dx, dx + dw, 2.2, fh, 2, -.18, frame); floor(F, dx, dx + dw, -.4, .1, 0); fascia(F, x0 + .02, x1 - .02, fh + .02, sign, h=.63); [lightpanel(F, x0 + w * (i + .5) / 3 - .7, x0 + w * (i + .5) / 3 + .7, z - .16, z + .16, fh - .02, *lp) for i in range(3) for z in np.arange(-1.2, -D + .6, -2.2)]
M = T(20, 0, -13, S); mart = lambda F, a, b: walkin(F, a, b, 8.4, a + 5.9, 'white', '#f4f4f0', 'tile', '#c4cac8', .9, 'h2', ('#f6fbff', 4.4))
building(M, 9, 9.2, 5, [(mart, None, {})], st=('punch', 'tile', '#b8a88e'))
for q in (1.2, 2.6): put(M, 'storage_shelf_books', q, 0.02, -.75, 180, s=.85, solid=False) if False else None
box(M, (.5, .02, -.95), (5.2, .8, -.45), c=.75); collide(M, .4, 5.3, -1.0, -.2); [put(M, 'decor_books_stack', q, .8, -.7, rnd.uniform(-10, 10), solid=False, s=.9) for q in np.arange(.9, 5.2, .5)]
for q in (-2.6, -4.7):
    for k in range(3): (put(M, 'shop_gondola_food', 1.3 + k * 1.35, .02, q, 0) if k != 1 and q > -3 else gondola(M, 1.3 + k * 1.35, .02, q - .2)); gondola(M, 1.3 + k * 1.35, .02, q - .2, 180); collide(M, .6 + k * 1.35, 2 + k * 1.35, q - .7, q + .3)
for k in range(5): put(M, 'shop_drinks_fridge', .9 + k * .95, .02, -7.9, 0, em=4, light=1.)
put(M, 'shop_freezer_chest', 7.6, .02, -7.7); box(M, (6.7, .02, -5.6), (7.25, .98, -1.6), c='#0b8f4a'); box(M, (6.6, .98, -5.7), (7.35, 1.03, -1.5), c=.8); collide(M, 6.6, 8.9, -5.7, -1.5); put(M, 'shop_cash_register', 6.95, 1.03, -2.6, -90, s=.8, solid=False); put(M, 'shop_cash_register', 6.95, 1.03, -4.4, -90, s=.8, solid=False); npc(M, 'worker_waiter', 7.9, .02, -3.2, -90); quad(M.at(8.82, 0, -2.1, -90), (-0, .9, 0) if False else (0, 1.1, 0), (3.0, 0, 0), (0, 1.5, 0), item='shelf_goods', e=.4, light=0) if False else quad(M.at(8.82, 0, -5.2, -90), (0, 1.1, 0), (3.0, 0, 0), (0, 1.5, 0), item='shelf_goods', e=.4, light=0)
npc(M, 'npc_woman_suit', 3.4, .02, -6.6, 180); npc(M, 'npc_man_suit', 2.2, .02, -1.5, 0); put(M, 'shop_basket_stack', 5.55, .02, -1.0); sounds.append(('mart', *M.p([6.7, 2, -.3])))
# lots along Y2
building(T(36, 0, -13, E_), 9.2, 7, 4, [(sh, 4.6, dict(kind='izakaya', sign='h18')), (up_, 2.4, dict(style='plain', sign='h27', door_item='door_steel', stand='stand5')), (bl, None, dict(stuff=False))], left=False, right='tenant', narrow=True, bw=.55, st=('punch', 'tile', '#6d5a4c'))
building(T(39, 0, -22, W_), 9, 7, 3, [(up_, 2.4, dict(style='red', down=True, sign='h12', door_item='door_wood', lan='lan0', menu=None)), (sh, 4.2, dict(kind='soba', sign='h19')), (bl, None, dict(stuff=False))], narrow=True, right=False, bw=.55, st=('punch', 'plaster', '#8a7a68'))
G2 = T(46, 0, -13, S); 
building(T(39, 0, -13, S), 7, .3, 3, [(sh if False else bl, None, dict(stuff=False))], st=('tenant', 'plaster', '#8a7a68'), blades=False) if False else None
F = T(29, 0, -13, S); wall(F, (0, 0), (7, 0), 0, GH, mat='tile', c=.45); [facade(F, 0, 7, GH + i * FH, GH + (i + 1) * FH, 'blank', 'tile', '#6d5a4c') for i in range(4)]; board(F, .6, 3.6, 2.5, 'b_tall0', e=1.2); board(F, 3.6, 6.2, 2.9, 'b_tea', e=1.2); put(F, 'shop_atm', 1.2, 0, .45, em=3); put(F, 'street_vending', 2.6, 0, .48, em=3, light=1.5); put(F, 'street_vending', 3.75, 0, .48, em=3, tint=(.5, .8, 1.5), light=1.5); put(F, 'service_post_box', 5.6, 0, .5)
F = T(39, 0, -13, S); wall(F, (0, 0), (7, 0), 0, GH, mat='plaster', c=.45); [facade(F, 0, 7, GH + i * FH, GH + (i + 1) * FH, 'punch', 'plaster', '#8a7a68') for i in range(3)]; fascia(F, .3, 6.7, 2.7, 'h24'); [blade(F, .4, GH + .3 + k * 4.2, None) for k in range(2)]; put(F, 'street_recycle', 2, 0, .5); put(F, 'bicycle_road', 4.6, 0, .5, 90)
building(T(46, 0, -13, S), 12, 8.8, 6, [(sh, 4.8, dict(kind='mart', sign='h29') if False else dict(kind='books', sign='h9')), (up_, 2.3, dict(style='wood', sign='h31', door_item='door_wood', stand='stand2')), (sh, None, dict(kind='bakery', sign='h30'))], right='plain', big='b_radio')
building(T(61, 0, -13, S), 23, 10, 5, [(sh, 6, dict(kind='clothes', sign='h23')), (up_, 2.4, dict(style='tile', sign='h28', door_item='door_glass')), (sh, 5.6, dict(kind='ramen', sign='h7')), (up_, 2.4, dict(style='neon', down=True, sign='h14', door_item='door_neon')), (sh, None, dict(kind='laundry', sign='h28'))], left='pg', st=('ribbon', 'tile', '#5d5a58'), big='b_shoe')
building(T(11.5, 0, -33, S), 9.5, 8, 6, [(sh, 5, dict(kind='sushi', sign='h6')), (up_, 2.2, dict(style='plain', sign='h17', door_item='door_steel')), (bl, None, dict(stuff=False))], left='tenant', narrow=True, bw=.55, st=('tenant', 'brick', '#6f4436'), sg=dict(left=[(sh, 5.1, dict(kind='bakery', sign='h25')), (st_, None, dict(graf='graf1'))]))
# ---- the red staircase from the photo: izakaya upstairs (enterable)
Z = T(21, 0, -33, S); hz = upper_windows([(2.4, 8.3, .7, 2.2)], 'plaster', '#4a4238'); hz.W = 9
r = building(Z, 9, 8.6, 1, [(up_, 3.4, dict(style='red', side='r', sign=None, door_item='door_wood', lan='lan0', menu='chalk0', stand='stand0', trim='#9c2413')), (sh, None, dict(kind='izakaya', sign='h1'))], st=('punch', 'plaster', '#4a4238'), upper={0: hz}, blades=False, narrow=True)[0]
quad(Z, (.1, 2.6, .06), (1.75, 0, 0), (0, .72, 0), item='noren0', c=1, e=.35); box(Z, (.05, 2.55, 0), (1.9, 3.36, .05), mat='wood', c='#d8d2c2')
awn = [quad(Z, (i * .3, 3.42, .62), (.29, 0, 0), (0, .4, -.62), c='#23262c', sub=.8) for i in range(30)]; [tube(Z, [(i * .3 + .29, 3.44, .64), (i * .3 + .29, 3.86, 0)], .035, 5, '#2c3038') for i in range(30)]
for k in range(5): tube(Z, [(1.95 + k * .06, 0, .06), (1.97 + k * .05, 1.2 + .2 * k, .07), (1.9 + k * .07, 2.2, .06), (2.1 + k * .03, 3.4, .06)], .016 + .006 * (k % 2), 4, '#9a9488')
x0, x1, z0, z1, h0 = r['x1'] + .1, 8.85, -8.4, -.22, FL
room(Z, x0, x1, z0, z1, h0, h0 + 2.75, 'wood', '#8a5a32', 'wood', '#6a4426', 'wood', '#5a3a22', front=[(x1 - 8.3, x1 - 2.4, h0 + .7, h0 + 2.2)], left=[(z1 - r['ze'] + .1, z1 - r['ze'] + 1.0, h0, h0 + 2.05)])
box(Z, (3.4, h0, -7.2), (8.0, h0 + 1.0, -6.7), mat='wood', c='#7a4c28'); box(Z, (3.3, h0 + 1.0, -7.25), (8.1, h0 + 1.05, -6.55), mat='wood', c='#c08a50'); collide(Z, 3.3, 8.85, -8.4, -6.55, h0, h0 + 2); [quad(Z, (3.4 + k * 2.7, h0 + 1.15, z0 + .04), (2.65, 0, 0), (0, 1.32, 0), item='shelf_bottle', e=.4, light=0) for k in range(2)]
npc(Z, 'worker_chef', 5.6, h0, -7.7)
for i, q in enumerate(np.arange(3.9, 7.9, .9)): put(Z, 'chair_bar_stool', q, h0, -6.1, solid=False); npc(Z, NP[(i * 5 + 2) % 12], q, h0 + .29, -6.12, 180, 'sit') if i in (1, 2) else seat(Z, q, h0, -6.12, 0, 1.3); put(Z, rnd.choice(['drink_beer_mug', 'meal_sushi_salmon', 'meal_rice_bowl']), q, h0 + 1.05, -6.85, solid=False)
for i, q in enumerate((3.6, 5.6, 7.6)): put(Z, 'asian_low_table', q, h0, -1.6, 90, s=(.9, .95, .55), solid=True); put(Z, 'drink_beer_mug', q - .3, h0 + .45, -1.6, solid=False); put(Z, 'meal_sushi_set', q + .3, h0 + .45, -1.6, solid=False); lantern(Z, q, h0 + 1.75, -1.6, ['lan3', 'lan2', 'lan4'][i], r=.2, h=.5, e=1.5, light=1.6); seat(Z, q, h0, -2.6, 180, .95)
for q in np.arange(3.8, 8, 1.2): pendant(Z, q, h0 + 1.9, -6.7, power=.8)
put(Z, 'asian_maneki_neko', 7.8, h0 + 1.05, -7.0, solid=False); put(Z, 'asian_daruma', 3.6, h0 + 1.05, -7.0, solid=False); quad(Z, (1.0 + x0, h0 + 1.3, z0 + .04), (1.2, 0, 0), (0, .8, 0), item='chalk3', e=.4, light=0) if False else None; put(Z.at(x1 - .02, 0, -4, -90), 'asian_scroll_wall', 0, h0 + .8, .03, solid=False); sounds.append(('izakaya', *Z.p([5.6, h0 + 1.2, -5]))); fill(Z, (4, 6.8), (-1.8, -4.2, -7.4), h0 + 2.5, '#ffbe7a', 3.8)
building(T(30, 0, -33, S), 9, 8, 3, [(sh, 4.4, dict(kind='ramen', sign='h0')), (up_, 2.3, dict(style='wood', down=True, sign='h19', door_item='door_wood', lan='lan2', stand='stand1')), (bl, None, {})], narrow=True, bw=.55, st=('balcony', 'plaster', '#8a7a68'))
building(T(39, 0, -33, S), 9, 8, 2, [(up_, 2.4, dict(style='red', sign='h12', door_item='door_wood', lan='lan3')), (sh, None, dict(kind='izakaya', sign='h18'))], narrow=True, right='plain', bw=.55, st=('punch', 'plaster', '#6a5a4a'))
# ---- jazz bar down the neon steps (enterable), Y1 south side
J = T(48, 0, -30.2, N_); r = building(J, 9, 8, 3, [(sh, 4.6, dict(kind='cafe', sign='h27')), (up_, 2.6, dict(style='neon', down=True, side='l', sign='h15', stand='stand3', w=1.4)), (bl, None, dict(stuff=False))], narrow=True, left=None, right='pg', bw=.55, st=('punch', 'brick', '#5a3a30'))[1]
x0, x1, z0, z1, h0 = .2, r['x0'] - .1, -7.9, -.3, -3.3
room(J, x0, x1, z0, z1, h0, h0 + 2.6, 'brick', '#5a3428', 'wood', '#4a2c1c', 'white', '#1a1210', right=[(-r['ze'] * -1 * -1 + 0, 0, 0, 0)] if False else [(r['ze'] - 1.0 - z0, r['ze'] - .1 - z0, h0, h0 + 2.05)])
box(J, (.9, h0, -6.6), (1.45, h0 + 1.05, -1.4), mat='wood', c='#3a2012'); box(J, (.85, h0 + 1.05, -6.7), (1.6, h0 + 1.1, -1.3), c='#6a3a1c'); collide(J, .2, 1.6, -6.7, -1.3, h0, h0 + 2); [quad(J.at(.24, 0, -1.4 - k * 2.6 * 1.0, 90), (0, h0 + 1.0, 0), (2.55, 0, 0), (0, 1.28, 0), item='shelf_bottle', e=.5, light=.3) for k in range(2)]
npc(J, 'worker_waiter', .6, h0, -3.4, 90)
for i, q in enumerate(np.arange(-6.2, -1.6, .95)): put(J, 'chair_bar_stool', 2.05, h0, q, solid=False); npc(J, NP[(i * 7) % 12], 2.05, h0 + .29, q, -90, 'sit') if i in (1, 3) else seat(J, 2.05, h0, q, 90, 1.3); put(J, rnd.choice(['drink_whiskey', 'drink_cocktail', 'drink_martini']), 1.35, h0 + 1.1, q, solid=False)
for q in np.arange(-6, -1.5, 1.1): pendant(J, 1.3, h0 + 1.75, q, '#ffb060', .8)
put(J, 'keys_piano_upright' if 'keys_piano_upright' in CAT else [k for k in CAT if 'piano' in k][0], x1 - 1.4, h0, -1.0, 180); put(J, 'chair_armchair_brown', x1 - .8, h0, -3.4, -90) ; seat(J, x1 - .85, h0, -3.4, 90 + 180 - 180, 1.05); strip(J, (x0 + .05, h0 + 2.5, -7.8), (x1 - .05, h0 + 2.5, -7.8), '#ff4fc8', 3.5); strip(J, (x0 + .05, h0 + 2.5, -.4), (x1 - .05, h0 + 2.5, -.4), '#5a7aff', 3.5); bulb(J, x1 - .7, h0 + 1.9, -3.4, '#ffb060', 1.0, cord=.6); sounds.append(('jazz', *J.p([x1 - 1.4, h0 + 1, -1.2]))); fill(J, (1.2, 3.4), (-1.8, -4.2, -6.6), h0 + 2.3, '#ffae78', 2.4)
building(T(58, 0, -30.2, N_), 10, 8, 3, [(sh, 4.4, dict(kind='flowers', sign='h11')), (up_, 2.4, dict(style='wood', sign='h20', door_item='door_wood', lan='lan1')), (sh, None, dict(kind='takoyaki', sign='h16'))], left='pg', narrow=True, bw=.55, st=('punch', 'plaster', '#7a6a5a'))
# alley walls: Y2 west upper part, clutter, wires, lantern strings
building(T(36, 0, -30.2, N_), 16, 7.9, 3, [(sh, 4.8, dict(kind='sushi', sign='h6')), (up_, 2.4, dict(style='wood', sign='h20', door_item='door_wood', lan='lan1', stand='stand0')), (sh, 4.6, dict(kind='records', sign='h13')), (up_, 2., dict(style='concrete', sign='h28', door_item='door_steel')), (bl, None, {})], left='pg', narrow=True, bw=.55, st=('punch', 'clad', '#7d7266'))
building(T(84, 0, -30.2, N_), 23, 7.1, 3, [(bl, None, dict(stuff=False))], right='pg', blades=False, st=('punch', 'concrete', '#86827a'))
F = T(36, 0, -22.2, E_); put(F, 'street_vending', 1.6, 0, .46, em=3, light=1.5); put(F, 'street_vending', 2.75, 0, .46, em=3, light=1.5, tint=(.6, .9, 1.5)); put(F, 'crate_metal', 4.4, 0, .5); put(F, 'crate_open', 4.4, 0, 1.3, 10) if False else None; [acunit(F, 5.6 + k * 1.3, 2.4) for k in range(2)]; pipe(F, 7.5, 0, 10); quad(F, (5.0, 1.0, .02), (.6, 0, 0), (0, .82, 0), item='paper6'); quad(F, (5.8, 1.1, .02), (.5, 0, 0), (0, .69, 0), item='paper2')
F = T(39, 0, -30.2, W_); box(F, (.6, 0, .05), (3.2, .5, .45), mat='wood', c='#6a4426'); [put(F, 'decor_plant_pot', q, .5, .25, s=.7, solid=False) for q in (.9, 1.6, 2.3, 2.9)]; put(F, 'bicycle_kids', 5, 0, .4, 90); pipe(F, 7.8, 0, 10); [quad(F, (4 + k * .75, 1.3, .02), (.55, 0, 0), (0, .55 / ITEM[i]['a'], 0), item=i) for k, i in enumerate(('b_live', 'b_ramen', 'paper7'))]
F = T(11.6, 0, -31.6, -90)
for s in (-1, 1): box(F, (s * 1.33 - .07, 0, -.07), (s * 1.33 + .07, 3.9, .07), mat='wood', c='#3a1a0c')
box(F, (-1.5, 3.2, -.1), (1.5, 3.85, .1), c='#2a1009', faces='lrtd'); quad(F, (-1.5, 3.21, .11), (3, 0, 0), (0, .625, 0), item='arch2', e=1.9); quad(F, (1.5, 3.21, -.11), (-3, 0, 0), (0, .625, 0), item='arch2', e=1.9); glow(F.p([0, 3.5, 0]), 1.9, '#ff9a4a', .3)
for i, x in enumerate(np.arange(15, 57, 4.2)): wire(W0, (x, 3.75, -30.25), (x, 3.75, -32.95), .18); lantern(W0, x, 2.85, -31.6 + (.5 if i % 2 else -.5), ['lan3', 'lan1', 'lan4', 'lan2'][i % 4], r=.2, h=.5, e=1.6, light=1.7)
for x, z in ((14, -30.9), (27.5, -30.8), (33, -32.4), (50, -30.9), (54.5, -31)): put(W0, rnd.choice(['crate_wood', 'barrel_wood', 'crate_open']), x, 0, z, rnd.uniform(-20, 20), .7)
for a, b_ in (((-46, 6.2, -15), (-43, 6.6, -17)), ((-46, 5.8, -22), (-43, 6.4, -20)), ((36, 6.4, -17), (39, 6.0, -19)), ((36, 6.8, -25), (39, 6.2, -23)), ((58, 6.2, -17), (61, 6.6, -20)), ((-20, 7.4, -28), (-26, 7.2, -34)), ((-48, 7.6, -28), (-52, 7.2, -34)), ((-64, 7.4, -28), (-60, 7.4, -34)), ((22, 5.4, -30.2), (25, 5.2, -33)), ((40, 5.6, -30.2), (44, 5.2, -33)), ((31, 6.0, -30.2), (29, 5.4, -33))): [wire(W0, np.array(a) + [k * .12, k * .1, 0], np.array(b_) + [k * .1, k * .14, 0], .35) for k in range(2)]
for i, z in enumerate((-15.5, -18.5, -21.5, -24.5)): wire(W0, (-46, 3.9, z), (-43, 3.9, z), .15); lantern(W0, -44.5 + (.35 if i % 2 else -.35), 2.95, z, ['lan2', 'lan3', 'lan1', 'lan4'][i], r=.2, h=.5, light=1.7)
put(W0, 'motorcycle_scooter', 60.4, 0, -17, 0); put(W0, 'street_vending', 58.5, 0, -24, 90, em=3, light=1.5); put(W0, 'cat_orange', 58.4, 0, -21, 60, solid=False); put(W0, 'bicycle_road', 60.6, 0, -26.5, 0); wall(W0, (61, -13), (61, -13), 0, 3) if False else None
F = T(61, 0, -30.2 + 7.2, W_) ;  points.append((np.array([59.5, 3.4, -20]), col(WARM) * 4, .1)); put(T(61, 0, -20, W_), 'lamp_wall' if 'lamp_wall' in CAT else 'lantern_wall', 0, 2.2, .1, solid=False)
# =============================================================== hidden shrine court x 48..64, z -52..-33
K = T(56, 0, -33, 0)
wall(K, (-8, -19), (-8, 0), 0, 6, mat='plaster', c=.4, sub=1.6) if False else wall(K, (-8, 0), (-8, -19), 0, 5, mat='plaster', c=.42, sub=1.6); wall(K, (8, -19), (8, 2.8), 0, 5, mat='concrete', c=.42, sub=1.6); wall(K, (-8, -19), (8, -19), 0, 6, mat='plaster', c=.42, sub=1.6)
for x in (-6, -2, 2, 6): put(K, 'asian_wall', x, 0, -18.4, solid=False)
collide(K, -8, 8, -18.75, -18.05)
put(K, 'asian_torii', 0, 0, -2.2, s=.78, solid=False); [collide(K, s * 1.31 - .16, s * 1.31 + .16, -2.36, -2.04) for s in (-1, 1)]; put(K, 'asian_torii_small', 0, 0, -8.4, s=1.35, solid=False); [collide(K, s * 1.3 - .12, s * 1.3 + .12, -8.5, -8.3) for s in (-1, 1)]
quad(K, (-1.2, .015, 0), (2.4, 0, 0), (0, 0, -13.2), mat='slab', c=.5, grp='ground', sub=30); put(K, 'asian_shrine_small', 0, 0, -14.8, s=2.0, em=3); put(K, 'asian_statue_foo_dog', -2.4, 0, -11.6, 20); put(K, 'asian_statue_foo_dog', 2.4, 0, -11.6, -20)
for x, z in ((-1.9, -4.6), (1.9, -4.6), (-1.9, -7), (1.9, -7), (-1.9, -10), (1.9, -10)): put(K, 'asian_lantern_stone', x, 0, z, s=.8, em=5, light=2.6); glow(K.p([x, 1.1, z]), .8, '#ffd070', .4)
put(K, 'asian_cherry_tree', -5.4, 0, -6.2, s=1.45, solid=False); collide(K, -5.7, -5.1, -6.5, -5.9); put(K, 'asian_cherry_tree', 5.6, 0, -13.2, 80, 1.3, solid=False); collide(K, 5.3, 5.9, -13.5, -12.9); put(K, 'asian_koi_pond', 5.1, 0, -6.6, 90, .85); put(K, 'asian_bamboo_fountain', 3.5, 0, -8.9, 200, .8, solid=False); put(K, 'bamboo_grove', -6.4, 0, -13.5, s=1.1); put(K, 'bamboo_grove', -6.6, 0, -16.6, 60, 1.1); put(K, 'bamboo_grove', 6.5, 0, -17, 20)
for x, z, yw in ((-4.4, -9.6, 90), (3.0, -4.2, -90)): put(K, 'street_bench', x, 0, z, yw); seat(K, x + (.08 if yw > 0 else -.08), 0, z, yw + 180, 1.1)
put(K, 'cat_white', -3.6, 0, -11.9, 40, solid=False); put(K, 'cat_orange', 1.0, .0, -12.9, -30, solid=False); sounds.append(('water', *K.p([4.2, .5, -7.4]))); [put(K, 'boulder_mossy', x, -.1, z, yw, .5, solid=False) for x, z, yw in ((-3.2, -13.2, 0), (3.4, -15, 90), (7, -10.4, 30))]
for x, z in ((-7.2, -3), (7.2, -3.4)): bulb(K, x, 3.2, z, '#ffcf94', 5, .08, cord=0); tube(K, [(x, 0, z), (x, 3.15, z)], .05, 5, .12)
# =============================================================== N road frontages and the angled roads
building(T(-11.5, 0, -43, E_) if False else T(-11.5, 0, -43, E_), 9.5, 10, 7, [(sh, 5.2, dict(kind='mart', sign='h2')), (up_, None, dict(style='tile', sign='h5', item='direct0', door_item='door_glass'))], left='plain'); building(T(-11.5, 0, -52.5, E_), 9.5, 10, 9, [(up_, 2.5, dict(style='red', sign='h12', lan='lan2')), (sh, None, dict(kind='clothes', sign='h22'))], big='b_beer')
building(T(11.5, 0, -51.5, W_), 10.5, 9, 8, [(sh, 6, dict(kind='cafe', sign='h3')), (up_, None, dict(style='blue', sign='h14', door_item='door_neon', stand='stand5'))], big='b_cat', right='plain', back='plain'); building(T(11.5, 0, -62, W_), 10.5, 9, 7, [(sh, None, dict(kind='drug', sign='h5')), (up_, 2.4, dict(style='concrete', sign='h21'))], back='plain')
for s, yw in ((-1, 130), (1, -130)):
    o = np.array([-11.5 * -s if s > 0 else -11.5, 0, -62.]); h = np.array([-math.sin(math.radians(40)) * (1 if s < 0 else -1), 0, -math.cos(math.radians(40))])
    for i in range(3): p = o + h * (12 * i if s < 0 else 12 * (i + 1)); building(T(*p, yw), 12, 9, 5 + (i * 2) % 4, [(sh, 6, dict(kind=['drug', 'clothes', 'books'][i], sign=f'h{(i * 5 + 9) % 32}')), (st_, None, dict(sign=f'h{(i * 3 + 20) % 32}'))], big=[None, 'b_moon', None][i])
# tower with the glowing 88
X = T(0, 0, -83, 0); lathe(X, [(7.6, 0), (7.6, 4.2), (7.2, 4.3), (7.2, 34.5), (7.5, 34.6), (7.5, 36), (6.8, 36), (0.01, 36)], 40, mat='panel', c='#2f8f94', e=.05); lathe(X, [(7.66, .2), (7.66, 3.9)], 24, mat='white', c=.9, item='shelf_goods', e=.7, arc=(-1.1, 1.1))
lathe(X, [(7.34, 27.2), (7.34, 33.6)], 16, item='tower88', e=1.9, arc=(-.85, .85)); lathe(X, [(7.34, 8), (7.34, 25.6)], 12, item='b_tall1', e=1.2, arc=(-.35, .35))
def flat(F, x, y, z, w, h, item, e): rects.append((F.p([x, y, z]), F.d([w, 0, 0]), F.d([0, h, 0]), F.d([0, 0, 1.]), np.array(ITEM[item]['m']) * e)); mirror.append((F.p([x, y, z]), F.d([w, 0, 0]), F.d([0, h, 0]), np.ones(3) * e, item, False, None))
flat(X, -4.8, 27.2, 7.4, 9.6, 5.6, 'tower88', 2.2); flat(X, -2.5, 8, 7.4, 5, 17.6, 'b_tall1', 1.2); glow(X.p([0, 30.4, 7.5]), 7, '#ff6a1a', .35); glow(X.p([0, 16, 7.6]), 8, '#40c0c0', .14); occl.append([0, 0, -83, 7.5, 7.5, 36, 0, .03, .1, .1])
for q in (-5, 0, 5): points.append((X.p([q, 1, 11]), col('#3ad0c8') * 30, .3))
for yw, x, z in ((-50, -23.4, -104.2), (50, 23.4 - 34 * math.cos(math.radians(50)), -104.2 + 34 * math.sin(math.radians(50)))): F = T(x, 0, z, yw); building(F, 34, 12, 6, [(sh, 10, dict(kind='clothes', sign='h26')), (sh, None, dict(kind='drug', sign='h5')), (sh, 10, dict(kind='cafe', sign='h3'))], st=('ribbon', 'panel', '#4c8a8e'), blades=False, boards=[(12, 6, 9, 'b_shoe')])
# =============================================================== south side of the avenue
b = lambda x1, *a, **k: building(T(x1, 0, 13, N_), *a, **k)
b(-26, 10, 10, 7, [(sh, 5.4, dict(kind='bakery', sign='h30')), (up_, None, dict(style='plain', sign='h27', door_item='door_glass', w=1.5))], left='ribbon', st=('ribbon', 'panel', '#8a9299'), big='b_radio', sg=dict(left=[(sh, 4.6, dict(kind='cafe', sign='h3')), (up_, 2.5, dict(style='blue', down=True, sign='h4', door_item='door_neon', stand='stand5')), (st_, None, dict(graf='graf0'))]))
b(-36, 12, 10, 6, [(sh, 5, dict(kind='ramen', sign='h0')), (up_, 2.4, dict(style='red', sign='h12', lan='lan1')), (sh, None, dict(kind='books', sign='h9'))]); b(-48, 12, 10, 8, [(sh, None, dict(kind='laundry', sign='h28')), (up_, 2.4, dict(style='blue', down=True, sign='h4', door_item='door_neon')), (st_, 4.2, dict(graf='graf0', sign='h21'))], big='b_cola')
b(-60, 12, 10, 5, [(sh, 6, dict(kind='drug', sign='h5')), (sh, None, dict(kind='soba', sign='h13'))]); b(-72, 12, 10, 7, [(sh, None, dict(kind='cafe', sign='h31')), (up_, 2.4, dict(style='tile', sign='h17'))], right='plain')
b(38, 12, 10, 8, [(sh, 4.8, dict(kind='sushi', sign='h6')), (up_, 2.4, dict(style='neon', sign='h15', door_item='door_neon')), (sh, None, dict(kind='flowers', sign='h11'))], right='tenant', st=('tenant', 'tile', '#8f8f8b'), big='b_cat', sg=dict(right=[(st_, 2.9, dict(graf='graf1')), (sh, 4.4, dict(kind='records', sign='h10')), (up_, None, dict(style='red', sign='h18', door_item='door_wood', lan='lan4', stand='stand1'))])); b(50, 12, 10, 6, [(sh, 6, dict(kind='clothes', sign='h23')), (up_, 2.3, dict(style='concrete', sign='h8')), (st_, None, dict(graf='graf1'))]); b(62, 12, 10, 7, [(sh, None, dict(kind='mart', sign='h2')), (up_, 2.4, dict(style='red', sign='h18', lan='lan4'))], big='b_train')
b(74, 12, 10, 5, [(sh, 5, dict(kind='takoyaki', sign='h16')), (sh, None, dict(kind='bakery', sign='h25'))]); b(86, 12, 10, 8, [(sh, None, dict(kind='cafe', sign='h3')), (up_, 2.4, dict(style='blue', sign='h14'))], left='plain')
# plaza sides
P = T(-26, 0, 44, E_); building(P, 10.5, 9, 5, [(sh, 5, dict(kind='takoyaki', sign='h24')), (up_, 2.6, dict(style='wood', sign='h31', door_item='door_wood', stand='stand2')), (sh, None, dict(kind='flowers', sign='h11'))], st=('punch', 'brick', '#a4553c')); building(T(-26, 0, 33.5, E_), 10.5, 9, 6, [(sh, 5.5, dict(kind='books', sign='h9')), (up_, 2.4, dict(style='red', sign='h12', lan='lan2')), (bl, None, {})], boards=[(3, 7, 5, 'b_ramen')])
building(T(26, 0, 23, W_), 10.5, 9, 7, [(sh, 5, dict(kind='ramen', sign='h7')), (up_, 2.4, dict(style='blue', down=True, sign='h14', door_item='door_neon')), (sh, None, dict(kind='takoyaki', sign='h16'))], big=None); building(T(26, 0, 33.5, W_), 10.5, 9, 5, [(sh, 6, dict(kind='drug', sign='h5')), (up_, 2.3, dict(style='plain', sign='h27')), (st_, None, dict(graf='graf0'))], st=('tenant', 'panel', '#4a4e55'))
screen([(25.6, 24.5), (25.6, 34.5)][::1] if False else [(25.6, 24.5), (25.6, 34.5)], 9.6, 5, 2, 3); box(W0, (25.62, 9.4, 24.3), (26, 14.8, 34.7), c=.05, sub=4)
# =============================================================== station
Q = T(26, 0, 44, N_); quad(Q, (0, .013, .15), (52, 0, 0), (0, 0, -4.6), mat='slab', c='#8a8780', sub=3)
wall(Q, (0, 0), (52, 0), 0, 5, [(17, 35, 0, 3.7)], reveal=.4, mat='panel', c=.55); room(Q, 17, 35, -7.5, -.4, .0, 3.7, 'tile', '#e6e6e0', 'slab', '#8f8c86', 'ceiling', .8, sides='blr'); [lightpanel(Q, x - 1.6, x + 1.6, z - .14, z + .14, 3.68, '#f6faff', 4.) for x in (19.5, 23.2, 26, 28.8, 32.5) for z in (-1.8, -4.4)]
for i, x in enumerate(np.arange(20.2, 32.2, 1.35)): box(Q, (x - .13, 0, -5.9), (x + .13, .98, -4.3), c=.62); box(Q, (x - .13, .98, -5.9), (x + .13, 1.02, -4.3), c='#1c9a4b', e=.5); collide(Q, x - .13, x + .13, -5.9, -4.3); 
for x in np.arange(20.9, 31, 1.35): quad(Q, (x - .33, 2.35, -4.3), (.66, 0, 0), (0, .33, 0), item='gate', e=1.8)
box(Q, (17.4, 2.3, -4.42), (34.6, 2.75, -4.32), c=.12, faces='fbd'); collide(Q, 17, 35, -5.5, -4.9); quad(Q, (22, 2.8, -4.3), (8, 0, 0), (0, .7, 0), item='guide1', e=1.2) if False else None; quad(Q, (17.8, 1.0, -7.44), (4.6, 0, 0), (0, 2.3, 0), item='b_koi', e=.9); quad(Q, (29.6, 1.0, -7.44), (4.6, 0, 0), (0, 2.3, 0), item='b_train', e=.9); quad(Q, (23, 1.4, -7.44), (6, 0, 0), (0, 1.0, 0), item='station', e=1.1)
npc(Q, 'worker_police', 18.6, 0, -4.4, 0); 
wall(Q, (0, 0), (52, 0), 5, 8.6, [(i * 4 + .6, i * 4 + 3.4, 5.6, 8.0) for i in range(13)], reveal=.2, mat='panel', c=.55, solid=False); [window(Q, i * 4 + .6, 5.6, 2.8, 2.4, z=-.2, lit=True) for i in range(13)]; quad(Q, (0, 8.6, 0), (52, 0, 0), (0, 0, -8), mat='concrete', c=.3, sub=4); fascia(Q, 17, 35, 3.85, 'station', h=1.6, t=.3, e=1.5); board(Q, 4, 3.6, 8, 'b_moon', e=1.25); board(Q, 40, 3.6, 8, 'b_shoe', e=1.0); occl.append([0, 0, 48, 26, 4, 8.6, 0, .1, .1, .12])
for x0, x1 in ((0, 17), (35, 52)): awning(Q, x0 + .5, x1 - .5, 3.3, .9, '#2a4a7a', '#e8e8e0') if False else None
for x in (3, 5, 7, 9.6): put(Q, 'street_vending', x, 0, .5, em=3, light=1.6, tint=[(1, 1, 1), (.5, .8, 1.5), (1, 1, 1), (.7, 1.2, .8)][int(x) % 4]); 
put(Q, 'service_post_box', 11.4, 0, .6); put(Q, 'street_phone_booth', 13.2, 0, .8, em=3); put(Q, 'shop_atm', 37, 0, .5, em=3); put(Q, 'cabinet_photo', 39.4, 0, .75, em=4); quad(Q, (42, 1, .03), (3, 0, 0), (0, 2, 0), item='map', e=.7)
# viaduct
V = T(0, 0, 0); box(V, (-140, 11.0, 52), (140, 12.4, 62), mat='concrete', c=.42, sub=6); box(V, (-140, 12.4, 52), (140, 13.3, 52.2), mat='concrete', c=.5, sub=6); [box(V, (x - .08, 12.4, 52.1), (x + .08, 18, 52.3), c=.12, sub=4) for x in np.arange(-130, 131, 20)]; [wire(V, (x, 17.4, 55), (x + 20, 17.4, 55), .25, .02) for x in np.arange(-130, 130, 20)]; [box(V, (x - .8, 0, 54), (x + .8, 11, 60), mat='concrete', c=.4, sub=4) for x in np.arange(-125, 126, 14)]
# =============================================================== plaza furniture
for x, z, s in ((-12, 20, 1.15), (12, 20, 1.2), (-15, 33, 1.1), (15, 33, 1.2), (4.5, 27, 1.0)):
    put(W0, 'tree_oak_autumn', x, .3, z, rnd.uniform(0, 360), s, solid=False); lathe(T(x, 0, z), [(1.5, 0), (1.5, .45), (1.25, .45), (1.25, .3), (.01, .3)], 18, mat='concrete', c=.55); collide(T(x, 0, z), -1.35, 1.35, -1.35, 1.35, 0, 1); points.append((np.array([x + 1.0, .5, z + .2]), col('#ffc47a') * 1.6, .1)); points.append((np.array([x - 1.0, .5, z - .2]), col('#ffc47a') * 1.6, .1))
    for k in range(4): F = T(x, 0, z, k * 90 + 45); put(F, 'street_bench', 0, 0, 2.15, 0, .95); seat(F, 0, 0, 2.2, 180, 1.1); 
dog = [k for k in CAT if CAT[k]['pack'] == 'animals' and k.startswith('dog')]; dg = 'dog_shiba' if 'dog_shiba' in dog else dog[0]
F = T(-4.6, 0, 19.5, 205); box(F, (-.75, 0, -.6), (.75, .35, .6), mat='concrete', c=.5); box(F, (-.55, .35, -.42), (.55, 1.35, .42), mat='concrete', c='#8a7a70'); put(F, dg, 0, 1.35, 0, s=1.5, desat=1, tint='#a8794a', solid=False); collide(F, -.75, .75, -.6, .6); quad(F, (-.3, .75, .43), (.6, 0, 0), (0, .3, 0), item='gate', e=0, c=.1) if False else None; points.append((F.p([0, 2.6, 2.2]), col(WARM) * 5, .1))
Kb = T(19.2, 0, 15.6, 200); box(Kb, (-2, 0, -3), (2, 3.2, 0), mat='tile', c='#c9c2b2'); quad(Kb, (-1.6, .1, .02), (1.7, 0, 0), (0, 2.1, 0), item='door_glass', e=1.); quad(Kb, (.4, .9, .02), (1.3, 0, 0), (0, 1.1, 0), item='wl1', e=1.); fascia(Kb, -1.9, 1.9, 2.4, 'koban', h=.7); collide(Kb, -2, 2, -3, 0); Kq = Kb.at(0, 0, -3, 180); board(Kq, -1.6, .75, 1.2, 'b_cat', z=.08, e=.9); board(Kq, .3, .9, 1.3, 'map', z=.08, e=.8); lathe(Kb.at(0, 3.45, -.3), [(.05, -.2), (.2, -.05), (.2, .1), (.05, .22)], 10, c='#ff2a1a', e=3.5); points.append((Kb.p([0, 3.4, .1]), col('#ff3020') * 1.5, .3)); npc(Kb, 'worker_police', -1.9, 0, .6)
for x, z, yw in ((-17, 42.6, 0),): put(W0, 'street_bike_rack', x, 0, z, yw) if False else None
for i in range(5): put(W0, ['bicycle_blue', 'bicycle_road', 'bicycle_kids'][i % 3], 17.5 + i * .75, 0, 40.5, 180 + rnd.uniform(-5, 5), solid=i in (0, 4))
F = T(-7.5, 0, 14.6, 180); box(F, (-1.6, .5, -.06), (1.6, 2.5, .06), c=.12); quad(F, (-1.5, .6, .07), (3, 0, 0), (0, 2, 0) if False else (0, 1.85, 0), item='map', e=1.0); quad(F, (1.5, .6, -.07), (-3, 0, 0), (0, 1.85, 0), item='b_koi', e=1.0); [box(F, (s - .05, 0, -.05), (s + .05, .5, .05), c=.12) for s in (-1.3, 1.3)]; collide(F, -1.6, 1.6, -.1, .1)
for x, z in ((-22, 38), (22, 38), (7.5, 15.5), (-7, 40), (8, 40)): put(W0, 'street_planter', x, 0, z, 90 if abs(x) > 20 else 0)
for x, z in ((0, 33), (-20, 30), (20, 27)): put(W0, 'street_lamp_double', x, 0, z, 0, .85, em=9, light=13.); [glow([x + s * 1.7, 5.3, z], 1.3, WHITE, .5) for s in (-1, 1)]
put(W0, 'street_recycle', 23.5, 0, 20, -90); put(W0, 'street_trash', -23.8, 0, 27); put(W0, 'gadget_balloons', -2.2, .9, 38, solid=False) if False else None
# =============================================================== avenue furniture
for x in np.arange(-78, 80, 19.5):
    for z, yw in ((-8.8, -90), (8.8, 90)):
        if abs(x) < 17 or (z < 0 and -33 < x < -20): continue
        put(W0, 'street_lamp_modern', x, 0, z, yw, em=9, light=13.); F = T(x, 0, z, yw); 
for z in (-20, -40, -56):
    for x, yw in ((-7.9, 0), (7.9, 180)): put(W0, 'street_lamp_modern', x, 0, z, yw, em=9, light=13.)
for z in (-24.5, -48): put(W0, 'tree_oak_autumn', -8.6, 0, z, 30, .8, solid=False); put(W0, 'tree_oak_autumn', 8.6, 0, z - 2, 110, .8, solid=False); [collide(W0, x - .2, x + .2, z - .2 + d, z + .2 + d) for x, d in ((-8.6, 0), (8.6, -2))]
for x in (-6, 6): put(W0, 'tree_oak_autumn', x, 0, -72.5, x * 9, 1.25, solid=False)
for x, z, yw, g0 in ((-16.2, -8.6, -90, 0), (16.2, 8.6, 90, 0), (8.3, -16.4, 180, 3)):
    F = T(x, 0, z, yw); put(F, 'traffic_light_arm', em=.1, light=0, solid=False); collide(F, -.15, .15, -.15, .15)
    for hx in (2.6, 4.6):
        for k, hy in enumerate((5.07, 5.40, 5.73)): sigs.append([*F.p([hx, hy, .31]), F.yaw, .12, g0 + k])
for x, z, yws in ((-8.7, -8.9, (0, 90)), (8.7, -8.9, (0, -90)), (-8.7, 8.9, (180, 90)), (8.7, 8.9, (180, -90))):  # walk / stop signals on the four corners
    tube(W0, [(x, 0, z), (x, 3.3, z)], .05, 6, .5); collide(W0, x - .1, x + .1, z - .1, z + .1)
    for yw in yws: F = T(x, 0, z, yw); box(F, (-.17, 2.5, .06), (.17, 3.2, .22), c=.06); sigs.append([*F.p([0, 3.02, .235]), F.yaw, .12, 7]); sigs.append([*F.p([0, 2.69, .235]), F.yaw, .12, 6])
quad(W0, (9.5, 4.6, -8.2), (3.4, 0, 0), (0, .64, 0), item='street_n', e=.9); quad(W0, (-13, 4.6, 8.25), (3.4, 0, 0), (0, .64, 0), item='street_n', e=.9) if False else quad(W0, (-9.6, 4.6, 8.2), (-3.4, 0, 0), (0, .64, 0), item='street_n', e=.9); [tube(W0, [(x, 0, z), (x, 5.3, z)], .07, 6, .3) for x, z in ((11.2, -8.3), (-11.3, 8.3))]
put(W0, 'street_bus_stop', -53, 0, 9.4, 180, em=3); put(W0, 'street_newsstand', 24, 0, -9.6 + .2, 0, .9, em=3) if False else None
for x, z, yw, m in ((-62, -9.4, 0, 'motorcycle_scooter'), (-60.8, -9.5, 8, 'motorcycle_sport'), (62.5, 9.3, 90, 'motorcycle_scooter'), (31, -9.6, 0, 'bicycle_blue'), (31.8, -9.6, 0, 'bicycle_road'), (50, -9.5, 5, 'bicycle_kids'), (-39, -9.4, -6, 'bicycle_road'), (-37.9, -9.4, 3, 'bicycle_blue')): put(W0, m, x, 0, z, yw)
for x, z in ((-66, -8.9), (33, -8.9), (55, -8.9), (-40, 8.9), (60, 8.9), (7.9, -33), (-7.9, -13.6)): put(W0, rnd.choice(['street_planter', 'street_planter', 'street_recycle']), x, 0, z, 0, .8)
for x, z in ((-30, 3), (40, -3), (0, -35), (-22, -31), (-60, -31), (30, -31.6), (70, 2)): put(W0, 'street_manhole', x, -.05 if abs(z) > 8 and abs(x) > 8 else -.14, z, solid=False)
# shopping street clutter
for x, z, yw, m in ((-68, -28.7, 185, 'bicycle_blue'), (-67.2, -28.7, 178, 'bicycle_kids'), (-75.7, -33.4, 0, 'crate_metal'), (-25, -28.8, 180, 'bicycle_road'), (-47.6, -33.4, 0, 'shop_gumball_machine'), (-33.6, -33.4, 0, 'street_planter'), (-15.5, -28.7, 180, 'street_planter'), (-63, -33.3, 0, 'service_barber_pole')): put(W0, m, x, 0, z, yw)
for x, z, yw, it in ((-55, -33.1, 0, 'chalk3'), (-35, -28.9, 180, 'chalk1'), (-19, -33.1, 0, 'chalk2'), (-39.6, -28.9, 180, 'paper5'), (34.3, -32.5, 0, 'chalk0'), (24.4, -30.8, 180, 'chalk3'), (-14, -12.4, 0, 'b_cat'), (49, -12.3, 0, 'chalk1'), (-20.4, 14.2, 160, 'b_live')): aframe(W0, x, z, it, yw)
# =============================================================== underpass
U = T(-20, 0, 24.2, S)  # goes north (-z): local flight
r = stairs(U, -1.2, 1.2, -4.2, 'tile', z_start=-.1, fh=2.6, landing=.05) if False else None
def kiosk(F, w, L, item):  # glass-and-steel shelter over an opening; mouth at z=0, flight runs to z=-L
    for s in (-1, 1):
        x = s * (w / 2 + .06); box(F, (x - .09, 0, -L), (x + .09, .95, 0), mat='panel', c=.6); quad(F, (x, .95, -L), (0, 0, L), (0, 1.5, 0), c='#9fc4d8', grp='glass'); quad(F, (x, .95, 0), (0, 0, -L), (0, 1.5, 0), c='#9fc4d8', grp='glass'); collide(F, x - .1, x + .1, -L, 0, 0, 2.5); [box(F, (x - .04, .95, q - .04), (x + .04, 2.5, q + .04), c=.25, sub=2) for q in np.linspace(-L + .05, -.05, 5)]
    box(F, (-w / 2 - .3, 2.45, -L - .1), (w / 2 + .3, 2.62, .5), c=.3); box(F, (-w / 2, 0, -L - .12), (w / 2, 2.45, -L), mat='panel', c=.6); collide(F, -w / 2, w / 2, -L - .12, -L, 0, 2.5); fascia(F, -w / 2, w / 2, 2.62, 'subway', h=.72, z=.3); quad(F, (-w / 2 + .2, 1.0, -L - .125), (0, 0, 0), (0, 0, 0)); lightpanel(F, -.12, .12, -L * .6, -.4, 2.44, '#f4fbff', 3.5)
def flight(F, w, dy, y0=0):
    n = round(-dy / .16); rise = dy / n; zs = 0; S = STY['tile']
    for i in range(n): z = -i * .3; quad(F, (-w / 2, (i + 1) * rise, z), (w, 0, 0), (0, 0, -.3), mat='concrete', c=.5, sub=1.2); quad(F, (w / 2, (i + 1) * rise, z), (-w, 0, 0), (0, -rise, 0), c=.32, sub=1.2); quad(F, (-w / 2, (i + 1) * rise + .004, z - .25), (w, 0, 0), (0, 0, -.045), c='#c9a21a', sub=2)
    L = n * .3; floor(F, -w / 2, w / 2, -L, 0.0, dy, 0); floor(F, -w / 2, w / 2, -.05, .15, 0); [tube(F, [(s * (w / 2 - .08), .85, .1), (s * (w / 2 - .08), dy + .85, -L)], .022, 5, .7) for s in (-1, 1)]; return L
UD = -4.2
FA = T(-20, 0, 24.4, S); LA = flight(FA, 2.4, UD); kiosk(FA, 2.4, 8.8, 'subway')  # plaza, going north
FB = T(-30.2, 0, -9.8, W_); LB = flight(FB, 2.4, UD); kiosk(FB, 2.4, 8.8, 'subway')  # north pavement: mouth at the west end, going east
def tunnel_wall(F, p0, p1, y0=UD, y1=0, hs=()): wall(F, p0, p1, y0, y1, hs, mat='tile', c='#d8d6cc', sub=1.2)
zA = 24.4 - LA; xB = -30.2 + LB; CH = UD + 2.6
# side walls of the flights
tunnel_wall(W0, (-21.2, 24.4), (-21.2, 15.6)); tunnel_wall(W0, (-21.2, 15.6), (-21.2, -8.6), y1=CH + .05); quad(T(-21.2, 0, -8.6, 90), (0, CH, 0), (2.4, 0, 0), (0, -CH, 0), mat='tile', c='#d8d6cc'); quad(T(-21.2, 0, -11.0, -90), (0, CH, 0), (2.4, 0, 0), (0, -CH, 0), mat='tile', c='#d8d6cc'); tunnel_wall(W0, (-18.8, -8.4 - 2.8), (-18.8, 15.6), y1=CH + .05); tunnel_wall(W0, (-18.8, 15.6), (-18.8, 24.4)); quad(W0, (-21.2, UD, zA), (2.4, 0, 0), (0, 0, -8.6 - zA), mat='slab', c=.5, sub=1.2) ; quad(W0, (-21.2, CH, -8.6), (2.4, 0, 0), (0, 0, 15.6 + 8.6), mat='ceiling', c=.7, sub=1.4); quad(W0, (-21.2, 0, 15.6), (2.4, 0, 0), (0, CH - 0, 0), c=.5) if False else quad(W0, (-21.2, CH, 15.6), (2.4, 0, 0), (0, -CH, 0), mat='tile', c='#d8d6cc')
floor(W0, -21.2, -18.8, -11.0, zA + .05, UD); quad(W0, (-21.2, UD, -8.6), (2.4, 0, 0), (0, 0, -2.4), mat='slab', c=.5, sub=1.2); quad(W0, (-21.2, CH, -11.0), (2.4, 0, 0), (0, 0, 2.4), mat='ceiling', c=.7, sub=1.4)
wall(W0, (-21.2, -11.0), (-18.8, -11.0), UD, 0, mat='tile', c='#d8d6cc'); wall(W0, (-30.2, -11.0), (-21.2, -11.0), UD, 0, mat='tile', c='#d8d6cc', sub=1.2); wall(W0, (-21.2, -8.6), (-30.2, -8.6), UD, 0, mat='tile', c='#d8d6cc', sub=1.2)
floor(W0, xB - .05, -21.1, -11.0, -8.6, UD); quad(W0, (xB, UD, -8.6), (-21.2 - xB, 0, 0), (0, 0, -2.4), mat='slab', c=.5, sub=1.2); 

for z in np.arange(13.4, -8.5, -3.6): lightpanel(W0, -20.14, -19.86, z - .7, z + .7, CH - .02, '#f2fbff', 5.)
for x in np.arange(xB + 1.2, -21.4, 3.0): lightpanel(W0, x - .7, x + .7, -9.94, -9.66, CH - .02, '#f2fbff', 5.)
for i, z in enumerate((12.6, 9.4, 6.2, 3.0, -.2, -3.4)):  # posters along the passage
    it = ['b_tea', 'b_cat', 'b_koi', 'b_beer', 'b_moon', 'b_radio'][i]; w = min(2.1, 1.35 * ITEM[it]['a']); h = w / ITEM[it]['a']
    for sx, yw in ((-21.17, 90), (-18.83, -90)):
        if (i + (sx > -20)) % 2: F = T(sx, UD, z, yw); quad(F, (-w / 2, .75, 0), (w, 0, 0), (0, h, 0), item=it, e=.8, light=.5); box(F, (-w / 2 - .05, .7, -.01), (w / 2 + .05, .75, .04), c=.2)
F = T(-20, CH - .42, 11.2, 180); quad(F, (1.1, 0, 0), (-2.2, 0, 0), (0, 2.2 / ITEM['guide0']['a'], 0), item='guide0', e=1.1); quad(F, (-1.1, 0, .02), (2.2, 0, 0), (0, 2.2 / ITEM['guide0']['a'], 0), item='guide1', e=1.1)
npc(W0, 'npc_man_old', -19.3, UD, 4.6, -90) if False else None; put(W0, 'street_vending', -19.25, UD, -7.2, -90, em=3, light=1.4); put(W0, 'cat_black', -20.9, UD, -5.4, 80, solid=False)
# =============================================================== edges of the walkable area, and the city beyond
for s in (-1, 1):
    for z in (-10.5, 10.5): F = T(s * 84.6, 0, z, 90); put(F, 'construction_barrier', -1.1, 0, 0, em=4); put(F, 'construction_barrier', 1.1, 0, 0, em=4); quad(F.at(0, 0, 0, 180 if s > 0 else 0), (-.8, 1.12, .05), (1.6, 0, 0), (0, .8, 0), item='toll', e=.5); box(F, (-.8, 1.1, -.04), (.8, 1.93, .04), c=.1, faces='lrtd'); put(F, 'construction_cone', -2.2, 0, .5, solid=False); put(F, 'construction_cone', 2.2, 0, .5, solid=False)
    collide(W0, s * 84.7 - .2, s * 84.7 + .2, -13, 13)
    F = T(s * 9.25, 0, -64, 0); put(F, 'construction_barrier', -1.1, 0, 0, em=4); put(F, 'construction_barrier', 1.1, 0, 0, em=4); quad(F, (-.8, 1.12, .05), (1.6, 0, 0), (0, .8, 0), item='toll', e=.5); box(F, (-.8, 1.1, -.04), (.8, 1.93, .04), c=.1, faces='lrtd')
collide(W0, -12, 12, -64.3, -63.9)
for s in (-1, 1):
    x0, x1 = (-230, -130) if s < 0 else (130, 230); gq(x0, x1, -8, 8, RY, 'asphalt', ASPH); gq(x0, x1, -13, -8, 0, 'paving', PAVE); gq(x0, x1, 8, 13, 0, 'paving', PAVE)
sk = random.Random(5)
def tower(x, z, w, d, h, yw=0, e=1.0):
    F = T(x, 0, z, yw); box(F, (-w / 2, 0, -d / 2), (w / 2, h, d / 2), mat='city', c=sk.choice(['#c8d4ff', '#ffe6c4', '#ffffff', '#e4ecff']), faces='flrb', sub=400, e=e * sk.uniform(.45, .9), light=0, refl=False); box(F, (-w / 2, h, -d / 2), (w / 2, h + 1.2, d / 2), c=.03, sub=400, faces='flrbt')
    if h > 60: [beacons.append([*F.p([a * w / 2, h + 1.6, b * d / 2]), sk.random()]) for a, b in ((-1, -1), (1, 1))]
for s in (-1, 1):
    x = 86
    while x < 225:
        for z in (-1, 1): w = sk.uniform(12, 20); h = sk.uniform(18, 52); tower(s * (x + w / 2), z * (13 + 9), w - .6, 18, h)
        x += w
for a in np.arange(0, 360, 7.5):
    for r0 in (165, 225):
        r = r0 + sk.uniform(-12, 22); x, z = r * math.sin(math.radians(a)) * 1.12, -25 + r * math.cos(math.radians(a))
        if abs(z) < 36: continue
        tower(x, z, sk.uniform(18, 34), sk.uniform(16, 28), sk.uniform(35, 78) * (1.0 if r0 < 200 else 1.6), sk.uniform(-20, 20), .8)
for x, z, w, h in ((-70, -62, 22, 44), (-44, -64, 20, 58), (-26, -78, 16, 40), (30, -78, 18, 52), (70, -66, 20, 60), (84, -40, 16, 38), (-96, -40, 16, 42), (-48, 36, 24, 46), (-74, 38, 20, 34), (50, 38, 22, 52), (76, 36, 18, 40), (96, -60, 20, 70), (-90, -84, 24, 74), (0, -150, 30, 70)): tower(x, z, w, 18, h)
