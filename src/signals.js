// One clock for the crossing: avenue green, side road green, then everyone walks at once.
const A = 24, Y = 3, R = 2, B = 14, P = 28; export const CYCLE = A + Y + R + B + Y + R + P;
export function signals(t) {
  let q = (t + 30) % CYCLE; const s = { ew: 0, ns: 0, ped: 0, left: 0, q };
  if (q < A) s.ew = 2; else if (q < A + Y) s.ew = 1; else if ((q -= A + Y + R) >= 0 && q < B) s.ns = 2; else if (q >= B && q < B + Y) s.ns = 1; else if ((q -= B + Y + R) >= 0) { s.left = P - q; s.ped = q < 9 ? 3 : q < 19 ? 2 : q < 24 ? 1 : 0; } // 3 = start walking, 2 = finish, 1 = flashing
  const f = s.ped === 1 ? (t * 2.5 % 1 < .5 ? 1 : 0) : 1; s.on = [+(s.ew === 2), +(s.ew === 1), +(s.ew === 0), +(s.ns === 2), +(s.ns === 1), +(s.ns === 0), s.ped ? f : 0, +(s.ped === 0)]; return s;
}
