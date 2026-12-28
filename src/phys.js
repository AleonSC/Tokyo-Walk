// Walking rules: which floor is under you, and which walls stop you.
export function makePhys(D) {
  const C = 3, grid = new Map(), fgrid = new Map(), key = (i, k) => i * 4096 + k;
  const put = (g, o, cx, cz, hx, hz, yaw) => { const c = Math.abs(Math.cos(yaw)), s = Math.abs(Math.sin(yaw)), ex = hx * c + hz * s + .4, ez = hx * s + hz * c + .4; for (let i = Math.floor((cx - ex) / C); i <= Math.floor((cx + ex) / C); i++) for (let k = Math.floor((cz - ez) / C); k <= Math.floor((cz + ez) / C); k++) { const q = key(i, k); g.has(q) ? g.get(q).push(o) : g.set(q, [o]); } };
  for (const c of D.cols) put(grid, [...c, Math.cos(c[4]), Math.sin(c[4])], c[0], c[1], c[2], c[3], c[4]);
  const big = [], small = f => f[2] < 6 || f[3] < 6;
  for (const f of D.floors) { const o = [...f, Math.cos(f[4]), Math.sin(f[4])]; f[2] > 20 && f[3] > 1 ? big.push(o) : put(fgrid, o, f[0], f[1], f[2], f[3], f[4]); }
  const inHole = (x, z) => D.holes.some(h => x > h[0] && x < h[1] && z > h[2] && z < h[3]);
  function ground(x, z, feet) {
    let best = null; const hole = inHole(x, z), test = f => { const dx = x - f[0], dz = z - f[1], u = f[7] * dx - f[8] * dz, w = f[8] * dx + f[7] * dz; if (Math.abs(u) > f[2] || Math.abs(w) > f[3]) return; if (hole && f[5] === f[6] && f[5] > -.2 && f[5] < .05 && f[2] > 1.4 && f[3] > 1.4) return; const y = f[5] + (f[6] - f[5]) * (w + f[3]) / (2 * f[3]); if (y <= feet + .6 && (best === null || y > best)) best = y; };
    for (const f of big) test(f); const l = fgrid.get(key(Math.floor(x / C), Math.floor(z / C))); if (l) for (const f of l) test(f); return best;
  }
  function push(x, z, feet, r = .25) {
    for (let it = 0; it < 3; it++) { let hit = false; const l = grid.get(key(Math.floor(x / C), Math.floor(z / C))); if (l) for (const c of l) {
      if (c[5] >= feet + 1.6 || c[6] <= feet + .4) continue; const dx = x - c[0], dz = z - c[1], u = c[7] * dx - c[8] * dz, w = c[8] * dx + c[7] * dz, px = c[2] + r - Math.abs(u), pz = c[3] + r - Math.abs(w); if (px <= 0 || pz <= 0) continue;
      let nu = u, nw = w; if (Math.abs(u) > c[2] && Math.abs(w) > c[3]) { const ex = Math.abs(u) - c[2], ez = Math.abs(w) - c[3], d = Math.hypot(ex, ez); if (d >= r) continue; const k = r / (d || 1e-4); nu = Math.sign(u) * (c[2] + ex * k); nw = Math.sign(w) * (c[3] + ez * k); } else if (px < pz) nu = (Math.sign(u) || 1) * (c[2] + r); else nw = (Math.sign(w) || 1) * (c[3] + r);
      x = c[0] + c[7] * nu + c[8] * nw; z = c[1] - c[8] * nu + c[7] * nw; hit = true; } if (!hit) break; }
    return [x, z];
  }
  function step(p, dx, dz) { // p = {x,z,feet}
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .12)); let moved = 0;
    for (let i = 0; i < n; i++) for (const [ax, az] of [[dx / n, dz / n], [dx / n, 0], [0, dz / n]]) { const [x, z] = push(p.x + ax, p.z + az, p.feet); const g = ground(x, z, p.feet); if (g === null || p.feet - g > 1.2) continue; const [x2, z2] = push(x, z, g); if (Math.hypot(x2 - x, z2 - z) > .02) continue; moved += Math.hypot(x - p.x, z - p.z); p.x = x; p.z = z; p.feet = g; break; }
    return moved;
  }
  return { ground, push, step, blocked: (x, z, feet, r) => { const [a, b] = push(x, z, feet, r); return Math.hypot(a - x, b - z) > .01; } };
}
