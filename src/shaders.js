// All shaders write display colours directly: light is baked, so there are no lights or post passes to pay for in VR.
export const V = `precision highp float; precision highp int;
uniform mat4 projectionMatrix, modelViewMatrix, viewMatrix, modelMatrix; uniform vec3 cameraPosition;
uniform float uT, uExp, uRain;
float fogAt(float d){ return 1. - exp(-d * mix(.0036, .0062, uRain)); }
vec4 nearHalf(vec4 p){ p.z = p.z * .5 - p.w * .5; return p; }   // the real world uses the front half of the depth range...
vec4 farHalf(vec4 p){ p.z = p.z * .5 + p.w * .5; return p; }    // ...and the reflected one the back half, so it always sits behind`;
export const F = `precision highp float; precision highp int; precision highp sampler2DArray;
uniform float uT, uExp, uRain; out vec4 o;
const vec3 FOG = vec3(.034, .030, .058);
vec3 tone(vec3 c){ c *= uExp; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); return pow(clamp(c, 0., 1.), vec3(1. / 2.2)); }`;
const PROBE = `
uniform sampler2D probe; uniform vec4 gr; uniform float lmax; vec3 lightAt(vec2 p){ vec3 l = textureLod(probe, (p - gr.xy) / gr.zw, 0.).rgb; return l * l * lmax; }`;
export const cityV = V + `
in vec4 aP; in vec2 aU; in vec4 aC; in vec4 aN, aD; uniform float us; out vec2 vU; out vec3 vC, vW, vN, vD; out float vF; flat out float vL;
void main(){ vec4 w = modelMatrix * vec4(aP.xyz, 1.); vW = w.xyz; vec4 m = viewMatrix * w; vU = aU / us; vC = aC.rgb; vN = aN.xyz; vD = aD.xyz; vL = aP.w; vF = fogAt(length(m.xyz)); gl_Position = nearHalf(projectionMatrix * m); }`;
const BUMP = `
uniform sampler2DArray nrm; uniform float nm;
vec3 bump(vec3 N, vec2 xy, float k){ vec3 a = dFdx(vW), b = dFdy(vW); vec2 c = dFdx(vU), d = dFdy(vU); vec3 q = cross(b, N), r = cross(N, a), T = q * c.x + r * d.x, B = q * c.y + r * d.y; float i = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); return normalize(N + (T * xy.x - B * xy.y) * i * k); }`;
export const cityF = F + PROBE + `
uniform sampler2DArray tex; uniform vec3 cameraPosition; in vec2 vU; in vec3 vC, vW, vN, vD; in float vF; flat in float vL;` + BUMP + `
void main(){ vec3 t = texture(tex, vec3(vU, vL)).rgb, c = t * vC;
  if (vL < nm) { vec3 b = texture(nrm, vec3(vU, vL)).rgb, N = normalize(vN), n = bump(N, b.xy * 2. - 1., 1.25), v = normalize(vW - cameraPosition); float len = length(vD); vec3 d = vD / max(len, .01); len = min(len, .98);
    c *= clamp(mix(1., max(dot(n, d), 0.) / max(dot(N, d), .22), len * .9), .25, 2.2);                     // relief lit from where the baked light really comes from
    vec3 r = reflect(v, n); float g = 1. - b.z, f = .04 + .5 * pow(1. - max(dot(-v, n), 0.), 5.), s = pow(max(dot(r, d), 0.), 4. + 120. * g * g) * (1. + 14. * g * g) * len; // sheen
    c += lightAt(vW.xz + N.xz * .6 + r.xz * 2.5) * (f * g * .55 + .035 * s) * exp(-max(vW.y - 4., 0.) * .14) * smoothstep(-3., -.5, vW.y + 1.) ; }
  o = vec4(tone(mix(c, FOG, vF)), 1.); }`;
// windows: a photographed room wrapped round a box behind the pane, with curtains or blinds, a frame and the street reflected in the glass
export const winV = V + `
in vec4 aP; in vec2 aU; in vec4 aC; in vec4 aN; uniform float us; out vec2 vU; out vec3 vW; flat out vec3 vN, vE; out float vF; flat out float vL, vS;
void main(){ vec4 w = modelMatrix * vec4(aP.xyz, 1.); vW = w.xyz; vec4 m = viewMatrix * w; vU = aU / us * 4.; vE = aC.rgb; vS = aC.a; vN = aN.xyz; vL = aP.w; vF = fogAt(length(m.xyz)); gl_Position = nearHalf(projectionMatrix * m); }`;
export const winF = F + PROBE + `
uniform sampler2DArray tex; uniform vec3 cameraPosition; in vec2 vU; in vec3 vW; flat in vec3 vN, vE; in float vF; flat in float vL, vS;
void main(){ vec2 cell = floor(vU), l = (vU - cell - .004) / .992; vec3 N = normalize(vN), T = normalize(vec3(N.z, 0., -N.x)), dx = dFdx(vW), dy = dFdy(vW), v = normalize(vW - cameraPosition);
  vec2 a = vec2(dot(dx, T), dot(dy, T)), b = vec2(dFdx(vU.x), dFdy(vU.x)), a2 = vec2(dx.y, dy.y), b2 = -vec2(dFdx(vU.y), dFdy(vU.y)); vec2 sz = clamp(vec2(dot(a, a) / max(dot(a, b), 1e-9), dot(a2, a2) / max(dot(a2, b2), 1e-9)), .3, 8.), p = vec2(l.x, 1. - l.y) * sz; float px = max(length(a), length(a2));
  vec3 h = vec3(fract(vS * 7.13), fract(vS * 13.7), fract(vS * 31.9)), R = vec3(max(sz.x * 1.7, 3.) * .5, 1.45, 1.9), P = vec3(p.x - sz.x * .5 + (h.x - .5) * .5, p.y - sz.y * .5 - .15, -R.z) / R, d = vec3(dot(v, T), v.y, max(-dot(v, N), .02)) / R; vec3 k = (sign(d) - P) / d; float t = min(min(k.x, k.y), k.z); vec3 q = P + d * t; float z = q.z * .5 + .5; vec2 u = q.xy / (1. + z);
  vec3 c = texture(tex, vec3((cell + clamp(vec2(u.x, -u.y) * .5 + .5, .012, .988)) * .25, vL)).rgb * vE; c *= 1. - .25 * z;
  float fold = .5 + .5 * sin(p.x * 46. + sin(p.y * 1.7 + vS * 9.) * .8), near = smoothstep(.03, .008, px), kd = vS * 9.; fold = mix(.5, fold, near); vec3 cloth = vE * mix(vec3(.42, .36, .27), vec3(.36, .40, .42), h.y) * (.55 + .5 * fold);
  float cw = kd < 3. ? 0. : kd < 6. ? sz.x * (.10 + .16 * h.z) : 0., side = cw > 0. ? smoothstep(0., .02 + px, cw + .02 * sin(p.y * 3. + vS * 20.) - min(p.x, sz.x - p.x)) : 0.;
  c = mix(c, cloth, side * .94); if (kd > 6. && kd < 8.) { float dn = kd > 7.3 ? sz.y * 1.1 : sz.y * (.25 + .4 * h.x), sl = mix(.55, smoothstep(.15, .4, abs(fract(p.y * 18.) - .5)), near); c = mix(c, vE * vec3(.34, .33, .30) * (.6 + .4 * sl), step(sz.y - dn, p.y) * mix(.75, 1., sl)); } else if (kd > 8.) c = mix(c, cloth * 1.15, .8);
  vec3 nn = normalize(N + T * (h.x - .5) * .05 + vec3(0., (h.y - .5) * .04, 0.)), r = reflect(v, nn); float f = .045 + .9 * pow(1. - max(dot(-v, nn), 0.), 5.); vec3 env = lightAt(vW.xz + N.xz * 2. + r.xz * 7.) * exp(-max(vW.y + r.y * 6. - 3., 0.) * .07) * .5 + vec3(.022, .024, .042) * smoothstep(-.1, .4, r.y);
  c = c * (1. - f) + env * f; vec2 e = min(p, sz - p); float m = min(e.x, e.y); if (sz.x > 1.15) m = min(m, abs(p.x - sz.x * .5) + .018); if (h.z > .6) m = min(m, abs(p.y - sz.y * .72) + .02); float fr = smoothstep(px, -px, m - .045);
  vec3 fc = (h.y > .45 ? vec3(.035, .033, .032) : vec3(.33, .34, .35)) * (lightAt(vW.xz + N.xz * 2.) * exp(-max(vW.y - 4., 0.) * .10) * (.35 + .5 * smoothstep(.045, .02, m)) + .02);
  o = vec4(tone(mix(mix(c, fc, fr), FOG, vF)), 1.); }`;
export const leafV = V + `
in vec4 aP; in vec2 aU; in vec4 aC; in vec4 aN; uniform float us; out vec2 vU; out vec3 vC; out float vF; flat out float vL;
void main(){ vec4 w = modelMatrix * vec4(aP.xyz, 1.); float s = uT * 1.1 + dot(w.xz, vec2(.9, 1.3)); w.xz += vec2(sin(s), cos(s * 1.3)) * .018 * aN.w * 2.; vec4 m = viewMatrix * w; vU = aU / us; vC = aC.rgb; vL = aP.w; vF = fogAt(length(m.xyz)); gl_Position = nearHalf(projectionMatrix * m); }`;
export const leafF = F + `
uniform sampler2DArray tex; in vec2 vU; in vec3 vC; in float vF; flat in float vL;
void main(){ vec4 t = texture(tex, vec3(vU, vL), -.7); if (t.a < .38) discard; o = vec4(tone(mix(t.rgb * vC, FOG, vF)), 1.); }`;
export const groundV = V + `
in vec4 aP; in vec2 aU; in vec4 aC; uniform float us; out vec2 vU; out vec3 vC; out vec3 vW; out vec3 vV; flat out float vL;
void main(){ vec4 w = modelMatrix * vec4(aP.xyz, 1.); vW = w.xyz; vV = w.xyz - cameraPosition; vU = aU / us; vC = aC.rgb; vL = aP.w; gl_Position = nearHalf(projectionMatrix * viewMatrix * w); gl_Position.z -= aC.a * .0004; }`;
export const groundF = F + `
uniform sampler2DArray tex, nrm; uniform sampler2D gmap, noise; uniform vec4 gr; uniform float lmax, uWet, nm; in vec2 vU; in vec3 vC, vW, vV; flat in float vL;
void main(){
  float d = length(vV), g = max(-vV.y / d, 0.); vec3 nr = vL < nm ? texture(nrm, vec3(vU, vL)).rgb : vec3(.5, .5, .6); vec2 bu = (nr.xy * 2. - 1.) * smoothstep(22., 6., d); vec3 l = texture(gmap, (vW.xz + bu * 1.5 - gr.xy) / gr.zw).rgb; l *= l * lmax;
  vec4 n = texture(noise, vW.xz * .043), n2 = texture(noise, vW.xz * .31 + n.xy * .1);
  float road = step(vW.y, -.04), pud = smoothstep(.42, .62, n.r * .75 + n2.g * .25 + road * .05), wet = uWet * mix(.55, 1., road);
  vec3 t = texture(tex, vec3(vU, vL)).rgb; float lum = dot(t, vec3(.333));
  float fr = .035 + .965 * pow(1. - g, 4.2), rough = mix(.30, 1., pud) * (.72 + .56 * n2.b) * mix(1., .8, lum) * (1.25 - .5 * nr.z) * (1. - min(length(bu) * 1.2, .6) * (1. - pud));
  if (uRain > .01) { vec2 c = vW.xz * 2.2, ci = floor(c); float r = 0.; for (int i = 0; i < 2; i++) { vec2 q = ci + float(i) * 17.3; vec2 h = fract(sin(vec2(dot(q, vec2(127.1, 311.7)), dot(q, vec2(269.5, 183.3)))) * 43758.5); float a = fract(uT * 1.3 + h.x * 7.); float s = length(fract(c) - .3 - h * .4) - a * .3; r += smoothstep(.05, 0., abs(s)) * (1. - a); } rough += r * .5 * uRain * smoothstep(16., 5., d); }
  float refl = clamp(fr * rough * wet * 1.25 + wet * .05 * pud, 0., .85);
  vec3 c = t * vC * l * mix(1., .62, wet * mix(.5, 1., pud)) * (1. + clamp(dot(bu, normalize(vV.xz)) * 1.3, -.45, .8)); c += l * wet * (.012 + .05 * n2.b) * mix(.4, 1., pud);
  float f = 1. - exp(-d * mix(.0036, .0062, uRain)); c = mix(c, FOG, f); refl *= 1. - f * .6;
  o = vec4(tone(c) * (1. - refl), 1. - refl); }`;
export const domeV = V + `
in vec3 position; out vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position * 50., 1.); gl_Position = vec4(p.xy, p.w * .99999, p.w); }`;
export const domeF = F + `
in vec3 vD; void main(){ vec3 d = normalize(vD); float h = abs(d.y); vec3 c = mix(vec3(.085, .062, .088), vec3(.010, .013, .030), pow(h, .42)); c += vec3(.05, .024, .03) * exp(-h * 7.) * (1. + .5 * d.x);
  if (d.y > .12) { vec3 q = floor(d * 170.); float s = fract(sin(dot(q, vec3(12.99, 78.23, 37.72))) * 43758.5); c += step(.9985, s) * .10 * (1. - uRain) * smoothstep(.12, .5, d.y); }
  o = vec4(tone(mix(c, FOG * 1.5, uRain * .6)), 1.); }`;
// reflected panels: the same signs upside-down below the road, blurred towards their edges
export const mirV = V + `
in vec2 position; in vec3 iO, iU, iV, iE; in vec4 iR; in vec2 iS; out vec2 vQ; out vec2 vT; out vec3 vE; flat out float vL; flat out vec4 vR;
void main(){ vec2 q = position; vec3 u = iU, v = iV, w = iO + u * q.x + v * q.y, c = iO + (u + v) * .5; float d = distance(c, cameraPosition); w.y = -.1 - w.y; vQ = q; float x = iS.y > .5 ? 1. - q.x : q.x; vT = iR.xy + iR.zw * vec2(clamp(x, .02, .98), 1. - clamp(q.y, .02, .98)); vR = iR; vL = iS.x; vE = iE * (1. - fogAt(d));
  vec3 n = cross(u, v); if (dot(n, cameraPosition - c) < 0. || d > 95.) { gl_Position = vec4(2., 2., 2., 1.); return; } gl_Position = farHalf(projectionMatrix * viewMatrix * vec4(w, 1.)); gl_Position.z -= .0006; }`;
export const mirF = F + `
uniform sampler2DArray tex; in vec2 vQ, vT; in vec3 vE; flat in float vL; flat in vec4 vR;
void main(){ vec2 e = smoothstep(vec2(-.04), vec2(.12, .10), vQ) * smoothstep(vec2(1.04), vec2(.88, .90), vQ); o = vec4(tone(texture(tex, vec3(vT, vL), 2.5).rgb * vE) * e.x * e.y, 0.); }`;
export const occV = V + `
in vec3 position; in vec3 normal; in vec4 iA; in vec4 iB; in vec3 iC; out vec3 vC; out float vF;
void main(){ vec3 p = position * vec3(iA.z, iB.x, iA.w); float c = cos(iB.y), s = sin(iB.y); vec3 w = vec3(iA.x + c * p.x + s * p.z, -.1 - p.y, iA.y - s * p.x + c * p.z); vec4 m = viewMatrix * vec4(w, 1.); vF = fogAt(length(m.xyz)); vC = iC * mix(.16, .03, position.y); gl_Position = farHalf(projectionMatrix * m); }`;
export const occF = F + `
in vec3 vC; in float vF; void main(){ o = vec4(tone(mix(vC, FOG, vF)), 1.); }`;
export const glowV = V + `
in vec2 position; in vec4 iP; in vec3 iC; uniform float uMir; out vec2 vQ; out vec3 vC;
void main(){ vec3 p = iP.xyz; if (uMir > .5) p.y = -.1 - p.y; vec4 m = viewMatrix * vec4(p, 1.); float d = length(m.xyz), r = iP.w; vQ = position; vC = iC * (1. - fogAt(d)) * smoothstep(r * .5, r * 1.6, d) * (uMir > .5 ? .8 : 1.); if (d > 120. || (uMir > .5 && (p.y > 0. || r < .4))) { gl_Position = vec4(2., 2., 2., 1.); return; }
  m.xyz *= max(1. - r * .55 / d, .2); r *= max(1. - r * .55 / d, .2); m.xy += position * r * (uMir > .5 ? vec2(.8, 1.5) : vec2(1.)); gl_Position = projectionMatrix * m; gl_Position = uMir > .5 ? farHalf(gl_Position) : nearHalf(gl_Position); }`;
export const glowF = F + `
in vec2 vQ; in vec3 vC; void main(){ float a = max(1. - length(vQ), 0.); o = vec4(vC * (a * a * .55 + a * a * a * a * .6) * uExp, 0.); }`;
export const glassV = V + `
in vec4 aP; in vec4 aC; out vec3 vW, vC; void main(){ vec4 w = modelMatrix * vec4(aP.xyz, 1.); vW = w.xyz; vC = aC.rgb; gl_Position = nearHalf(projectionMatrix * viewMatrix * w); }`;
export const glassF = F + `
uniform sampler2D probe; uniform vec4 gr; uniform float lmax; uniform vec3 cameraPosition; in vec3 vW, vC;
void main(){ vec3 n = normalize(cross(dFdx(vW), dFdy(vW))), v = normalize(vW - cameraPosition); float c = abs(dot(n, v)); vec3 r = reflect(v, n); vec3 l = texture(probe, (vW.xz + r.xz * 5. - gr.xy) / gr.zw).rgb; l *= l * lmax; float f = .05 + .7 * pow(1. - c, 4.); o = vec4(tone(l * 1.3) * f + tone(vC * l) * .06, .07 + f * .4); }`;
export const ledV = V + `
in vec3 position; in vec2 uv; in float aL; out vec2 vU; flat out float vL; out float vF; void main(){ vec4 m = modelViewMatrix * vec4(position, 1.); vU = uv; vL = aL; vF = fogAt(length(m.xyz)); gl_Position = nearHalf(projectionMatrix * m); }`;
export const ledF = F + `
uniform sampler2DArray tex; uniform vec4 led[4]; uniform float ledL[4]; in vec2 vU; flat in float vL; in float vF;
vec3 pic(int i, vec2 u, vec2 dx, vec2 dy){ vec4 r = led[i]; vec2 q = vec2(fract(u.x), u.y); return textureGrad(tex, vec3(r.xy + r.zw * clamp(q, .004, .996), ledL[i]), dx * r.zw, dy * r.zw).rgb; }
void main(){ vec2 dx = dFdx(vU), dy = dFdy(vU); float t = uT / 9. + vL * .37, k = floor(t), f = smoothstep(.93, 1., fract(t)); int a = int(mod(k + vL, 4.)), b = int(mod(k + vL + 1., 4.));
  float z = 1. + .035 * sin(uT * .5 + vL); vec2 u = (vU - .5) / z + .5; float w = step(1. - fract(u.x), f); vec3 c = mix(pic(a, u, dx, dy), pic(b, u, dx, dy), w); vec2 g = abs(fract(vU * vec2(150., 150.)) - .5); float px = 1. - smoothstep(.0, .5, max(length(dx), length(dy)) * 150.); c *= 1. - px * .75 * smoothstep(.26, .5, max(g.x, g.y));
  o = vec4(tone(mix(c * 1.55, FOG, vF)), 1.); }`;
export const manV = V + PROBE + `
in vec4 aP, aN, aJ, aW, iA, iB, iL, iC; in vec2 aU; uniform highp sampler2D bones; out vec2 vU; out vec3 vL; out vec3 vR; out float vF; flat out vec4 vK;
mat3x4 pose(int r, int b){ return mat3x4(texelFetch(bones, ivec2(b, r), 0), texelFetch(bones, ivec2(b + 1, r), 0), texelFetch(bones, ivec2(b + 2, r), 0)); }
void main(){ int kind = int(aN.w * 127. + .5); if (kind > 2 && iC.z < .5) { gl_Position = vec4(2., 2., 2., 1.); return; }
  int r0 = int(iB.x), r1 = int(iB.y); mat3x4 m = mat3x4(0.);
  for (int i = 0; i < NB; i++) { float w = aW[i]; if (w < .004) break; int b = int(aJ[i]) * 3; m += w * (LERP ? pose(r0, b) * (1. - iB.z) + pose(r1, b) * iB.z : pose(iB.z > .5 ? r1 : r0, b)); }
  float tw = NB == 2 ? 1. / max(aW.x + aW.y, .01) : 1.; vec4 p = vec4(aP.xyz / 16000., 1.); vec3 q = p * m * tw, n = normalize(vec4(aN.xyz, 0.) * m); float up = q.y; q *= iB.w;
  float c = cos(iA.w), s = sin(iA.w); q = vec3(c * q.x + s * q.z, q.y, -s * q.x + c * q.z) + iA.xyz; n = vec3(c * n.x + s * n.z, n.y, -s * n.x + c * n.z); vec3 v = normalize(q - cameraPosition);
  vec3 l = iL.r >= 0. ? iL.rgb * (.74 + .42 * n.y + .16 * n.x + .10 * n.z) : lightAt(q.xz + n.xz * 2.1) * (.66 + .46 * n.y); l *= mix(.62, 1.12, smoothstep(0., 1.5, up)); float f = pow(1. - max(dot(-v, n), 0.), 3.); vec3 r = reflect(v, n);
  vL = l * 1.12 + .005; vR = (iL.r >= 0. ? iL.rgb : lightAt(q.xz + r.xz * 6.)) * f * .16; vU = aU; vK = vec4(iC.x, iC.y, float(kind), iL.w); vec4 e = viewMatrix * vec4(q, 1.); vF = fogAt(length(e.xyz)); gl_Position = nearHalf(projectionMatrix * e); }`;
export const manF = F + `
uniform sampler2DArray ppl; uniform float uL; in vec2 vU; in vec3 vL, vR; in float vF; flat in vec4 vK;
void main(){ if (vK.z > 2.5) { vec2 g = vU * 2.; o = vec4(vK.z > 3.5 ? tone(vL * .02) : tone(mix(vec3(.55, .72, 1.) * (.6 + .4 * step(.5, fract(g.y * 5.))), FOG, vF)), 1.); return; }
  vec4 t = texture(ppl, vec3(vU, uL)); if (vK.z > 1.5 && t.a < .42) discard; vec3 a = t.rgb;
  if (vK.z < .5) { float ch = cos(vK.x), sh = sin(vK.x); vec3 z = vec3(.57735), h = max(a * ch + cross(z, a) * sh + z * dot(z, a) * (1. - ch), 0.); h = mix(vec3(dot(h, vec3(.3, .5, .2))), h, vK.y) * vK.w; a = mix(a, h, t.a); }
  o = vec4(tone(mix(a * vL + vR * (.4 + a), FOG, vF)), 1.); }`;
export const plainF = F + `
in vec3 vC; in float vF; void main(){ o = vec4(tone(mix(vC, FOG, vF)), 1.); }`;
export const carV = V + PROBE + `
in vec4 aP, aN, aC, aX, iA, iB; in vec2 aU; in vec3 iC; uniform float scale, uSelf; out vec3 vW, vN, vC, vL, vI; out vec2 vU; out float vF; flat out vec4 vK;
void main(){ vec3 p = aP.xyz / scale, n = aN.xyz; if (aX.x > .5) { float cy = aX.y * .001, cz = aX.z * .001, a = iB.x, y = p.y - cy, z = p.z - cz, c = cos(a), s = sin(a); p.y = cy + c * y - s * z; p.z = cz + s * y + c * z; n.yz = vec2(c * n.y - s * n.z, s * n.y + c * n.z); }
  float c = cos(iA.w), s = sin(iA.w); vec3 q = vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z) + iA.xyz; n = normalize(vec3(c * n.x + s * n.z, n.y, -s * n.x + c * n.z)); vW = q; vN = n; vU = aU; vC = pow(aC.rgb, vec3(2.2)); vI = iC;
  vL = lightAt(q.xz + n.xz * 2.5) * (.62 + .42 * n.y) * mix(.45, 1.05, smoothstep(.1, .9, p.y)) * uSelf; vK = vec4(floor(aN.w * 127. + .5), aP.w, aC.a, iB.y); vec4 m = viewMatrix * vec4(q, 1.); vF = fogAt(length(m.xyz)); gl_Position = nearHalf(projectionMatrix * m); }`;
// a cheap stand-in for a reflection map: where the mirrored ray meets the shop fronts across the street, there are signs and lit windows
const STREET = `
float h1(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 street(vec3 P, vec3 r, float ro){ bool ew = abs(P.z) < 10.; vec2 a = ew ? vec2(P.z, r.z) : vec2(P.x, r.x); float t = clamp(((a.y < 0. ? -1. : 1.) * (ew ? 13.5 : 11.5) - a.x) / (abs(a.y) < .02 ? .02 * (a.y < 0. ? -1. : 1.) : a.y), 0., 45.); vec3 h = P + r * t; if (h.y < 0.) { t = P.y / -r.y; return lightAt(P.xz + r.xz * t) * .10; }
  vec2 u = vec2((ew ? h.x : h.z) / 2.6, h.y / 1.15), k = floor(u), f = abs(u - k - .5); float w = max(max(length(dFdx(u)), length(dFdy(u))), ro), e = h1(k), g = h1(k + 71.), on = step(.64, e) * smoothstep(.5, .5 - min(w, .3) - .12, max(f.x, f.y)); vec3 hue = mix(vec3(1., .84, .62), .5 + .5 * cos(6.283 * (g * 3. + vec3(0., .33, .67))), step(.55, g) * .75);
  vec3 c = lightAt(h.xz - (ew ? vec2(0., sign(r.z)) : vec2(sign(r.x), 0.)) * 2.) * exp(-h.y * .13) * .55; c += mix(hue * on * 2.4, vec3(.42, .36, .30), smoothstep(.35, 1.1, w)) * smoothstep(17., 5., h.y) * (.35 + .65 * smoothstep(.2, 1., h.y)); return mix(c, vec3(.020, .021, .045), smoothstep(15., 24., h.y)); }`;
export const carF = F + PROBE + STREET + `
uniform sampler2DArray ppl; uniform vec3 cameraPosition; in vec3 vW, vN, vC, vL, vI; in vec2 vU; in float vF; flat in vec4 vK;
void main(){ int k = int(vK.x + .5); vec3 n = normalize(vN), v = normalize(vW - cameraPosition), a = vC; if (dot(n, v) > 0.) n = normalize(n - v * dot(n, v) * 1.02); vec4 t = vK.y > -.5 ? texture(ppl, vec3(vU, vK.y)) : vec4(1.); float gl = vK.z, em = 0.;
  if (k == 1) a *= vI; else if (k == 6) a *= t.rgb; else if (k == 7) a *= mix(t.rgb, vI * t.r, clamp((t.a - .02) * 1.02, 0., 1.)); else if (k == 8) { a *= t.rgb; em = clamp((t.a - .03) * 1.03, 0., 1.); }
  vec3 r = reflect(v, n); float c = max(dot(-v, n), 0.), f = pow(1. - c, 5.); vec3 R = street(vW, r, clamp(1.15 - gl * 1.7, 0., 1.2)), col;
  if (k == 4) col = vC * 2.6; else if (k == 5) col = vC * (.45 + 2.6 * vK.w) + R * .05; else if (k == 3) col = a * (R * .8 + vL * .12); else if (k == 2) col = a * vL + R * (.07 + .75 * f); else col = a * vL * (1. - em) + R * gl * (.055 + .6 * f) + t.rgb * em * 1.15;
  o = vec4(tone(mix(col, FOG, vF)), 1.); }`;
export const blobV = V + `
in vec2 position; in vec4 iP; in vec4 iS; out vec2 vQ; out vec2 vK; void main(){ vec2 p = position * iS.xy; float c = cos(iP.w), s = sin(iP.w); vQ = position; vK = iS.zw; vec4 m = viewMatrix * vec4(iP.x + c * p.x + s * p.y, iP.y, iP.z - s * p.x + c * p.y, 1.); gl_Position = nearHalf(projectionMatrix * m); gl_Position.z -= .0011; }`;
export const blobF = F + `
in vec2 vQ; in vec2 vK; void main(){ float a = max(1. - length(vQ), 0.); a = a * a * (3. - 2. * a); o = vec4(vec3(1., .88, .68) * a * vK.y, a * vK.x); }`;
export const sigV = V + `
in vec2 position; in vec4 iP; in vec2 iS; uniform float on[8]; out vec2 vQ; flat out vec3 vC; void main(){ float c = cos(iP.w), s = sin(iP.w); vec2 p = position * iS.x; int k = int(iS.y + .5); vec3 col = k == 0 || k == 3 || k == 6 ? vec3(.06, 1., .55) : k == 1 || k == 4 ? vec3(1., .62, .05) : vec3(1., .07, .04); vC = col * mix(.006, 2.6, on[k]); vQ = position; gl_Position = nearHalf(projectionMatrix * viewMatrix * vec4(iP.x + c * p.x, iP.y + p.y, iP.z - s * p.x, 1.)); gl_Position.z -= .0004; }`;
export const sigF = F + `
in vec2 vQ; flat in vec3 vC; void main(){ if (dot(vQ, vQ) > 1.) discard; o = vec4(tone(vC), 1.); }`;
export const rainV = V + `
in vec2 position; in vec3 iP; uniform sampler2D roof; uniform vec4 gr; out float vA; void main(){ vec3 b = vec3(22., 11., 22.); vec3 c = cameraPosition; vec3 p = iP * b; p.y -= uT * 9.5; p.x += uT * .6; p = c + mod(p - c + b * .5, b) - b * .5; float h = texture(roof, (p.xz - gr.xy) / gr.zw).r * 60.; vec3 dir = normalize(vec3(-.06, 1., 0.)); vec3 side = normalize(cross(dir, p - c)); float d = distance(p.xz, c.xz); vec3 w = p + dir * position.y * .34 + side * position.x * .0035 * (1. + d * .12); vA = (.10 + .10 * position.y) * smoothstep(.5, 1.6, d) * step(h - .4, p.y) * step(-.1, p.y) * uRain; gl_Position = vA <= 0. ? vec4(2., 2., 2., 1.) : nearHalf(projectionMatrix * viewMatrix * vec4(w, 1.)); }`;
export const rainF = F + `
in float vA; void main(){ o = vec4(vec3(.75, .8, 1.) * vA, 0.); }`;
export const vigV = V + `
in vec2 position; out vec3 vD; void main(){ vec4 p = inverse(projectionMatrix) * vec4(position, 1., 1.); vD = p.xyz / p.w; gl_Position = vec4(position, -1., 1.); }`;
export const vigF = F + `
in vec3 vD; uniform float uV; void main(){ float a = acos(clamp(-normalize(vD).z, -1., 1.)); o = vec4(0., 0., 0., smoothstep(mix(1.3, .52, uV), mix(1.6, .80, uV), a) * min(uV * 1.6, 1.) * .96); }`;
export const panelV = V + `
in vec3 position; in vec2 uv; out vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position.z = -gl_Position.w * .999; }`;
export const panelF = F + `
uniform sampler2D map; uniform float uA; in vec2 vU; void main(){ vec4 t = texture(map, vU); o = vec4(t.rgb * uA, t.a * uA); }`;
export const brollyV = V + PROBE + `
in vec3 position; in vec3 normal; in float aK; in vec4 iA; in vec4 iC; out vec4 vC; out float vF; void main(){ vec3 q = position + iA.xyz, v = normalize(q - cameraPosition); vec4 m = viewMatrix * vec4(q, 1.); vF = fogAt(length(m.xyz)); vec3 l = lightAt(q.xz + normal.xz * 2.); float f = pow(1. - abs(dot(v, normal)), 2.5); vC = aK > .5 ? vec4(vec3(.12) * l, 1.) : vec4((iC.rgb * (.85 + .3 * normal.y) + f * .35 * lightAt(q.xz + reflect(v, normal).xz * 5.)) * l * 1.2, min(iC.a + f * .5, 1.)); gl_Position = nearHalf(projectionMatrix * m); }`;
export const brollyF = F + `
in vec4 vC; in float vF; void main(){ o = vec4(tone(mix(vC.rgb, FOG, vF)) * vC.a, vC.a); }`;
