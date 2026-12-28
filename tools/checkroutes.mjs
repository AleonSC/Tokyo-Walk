import fs from 'fs'; import {makePhys} from '../src/phys.js'; import {N, E} from '../src/routes.js';
const D = JSON.parse(fs.readFileSync('site/data/city.json')), P = makePhys(D); let bad = 0;
for (const [a, b, w] of E) { const A = N[a], B = N[b]; if (!A || !B) { console.log('missing', a, b); continue; } const L = Math.hypot(B[0] - A[0], B[1] - A[1]), n = Math.ceil(L / .3), px = -(B[1] - A[1]) / L, pz = (B[0] - A[0]) / L, m = new Map(); for (const s of [-1, 0, 1]) for (let i = 0; i <= n; i++) { const x = A[0] + (B[0] - A[0]) * i / n + px * w * s, z = A[1] + (B[1] - A[1]) * i / n + pz * w * s; if (P.blocked(x, z, 0, .2)) { const k = `${s}`; m.has(k) ? m.get(k).push([x.toFixed(1), z.toFixed(1)]) : m.set(k, [[x.toFixed(1), z.toFixed(1)]]); } } for (const [k, v] of m) { bad++; console.log(a, b, 'side', k, v.length, 'from', v[0].join(), 'to', v.at(-1).join()); } }
// can every destination be reached on foot? flood fill from the plaza, half-metre steps, across floors
const seen = new Map(), Q = [{x: 0, z: 30, feet: 0}], id = p => `${Math.round(p.x / .35)},${Math.round(p.z / .35)},${Math.round(p.feet / 1.2)}`; seen.set(id(Q[0]), 1); let h = 0; const lv = {};
while (h < Q.length) { const p = Q[h++]; for (const [dx, dz] of [[.35, 0], [-.35, 0], [0, .35], [0, -.35]]) { const q = {...p}; P.step(q, dx, dz); const k = id(q); if (!seen.has(k)) { seen.set(k, 1); Q.push(q); } } }
const near = (x, y, z, r = 1.2) => Q.some(q => Math.abs(q.feet - y) < .5 && Math.hypot(q.x - x, q.z - z) < r);
console.log('cells', Q.length, 'route conflicts', bad); let un = 0; for (const s of D.seats) if (!near(s[0], s[1], s[2], 1.5)) { un++; console.log('seat unreachable', s.join()); }
for (const s of D.sounds) console.log(s[0], [.5, 1, 1.5, 2].some(k => near(s[1], s[2] - k, s[3], 4)) ? 'reachable' : 'NOT reachable'); 
const f = Q.map(q => q.feet); console.log('lowest', Math.min(...f).toFixed(2), 'highest', Math.max(...f).toFixed(2), 'unreachable seats', un); const out = Q.filter(q => Math.abs(q.x) > 90 || q.z < -66 || q.z > 55); console.log('escaped cells', out.length, out.slice(0, 3));
// how many stair landings (up or down) can be walked to
let L = 0, R = 0; const miss = []; for (const s of D.floors) if (Math.abs(s[5] - s[6]) > 2) { L++; const lo = Math.abs(s[5]) > Math.abs(s[6]) ? s[5] : s[6], w = lo === s[5] ? -s[3] : s[3], c = Math.cos(s[4]), n = Math.sin(s[4]), x = s[0] + n * w, z = s[1] + c * w; near(x, lo, z) ? R++ : miss.push([x.toFixed(1), lo.toFixed(1), z.toFixed(1)].join()); } console.log('stairs', R, 'of', L, 'walkable to the end', miss.join(' | '));

fs.writeFileSync('out/reach.bin', Buffer.from(new Float32Array(Q.flatMap(q => [q.x, q.feet, q.z])).buffer));
