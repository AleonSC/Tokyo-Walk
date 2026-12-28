// World rotations and positions of every bone in a motion-capture FBX, sampled at 30 fps: node tools/fbxdump.mjs outdir a.fbx ...
globalThis.window = globalThis; globalThis.self = globalThis; globalThis.document = { createElementNS: () => ({ addEventListener() {}, style: {} }) };
const T = await import('three'); const { FBXLoader } = await import('three/examples/jsm/loaders/FBXLoader.js'); import fs from 'fs'; import path from 'path';
const [, , out, ...files] = process.argv;
for (const f of files) {
  const b = fs.readFileSync(f), o = new FBXLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), ''); const a = o.animations[0], mx = new T.AnimationMixer(o); mx.clipAction(a).play();
  const B = []; o.traverse(n => { if (/^Bip01/.test(n.name)) B.push(n); }); const n = Math.round(a.duration * 30), d = new Float32Array(n * B.length * 7), q = new T.Quaternion(), p = new T.Vector3();
  for (let i = 0; i < n; i++) { mx.setTime(i / 30); o.updateMatrixWorld(true); B.forEach((x, k) => { x.getWorldQuaternion(q); x.getWorldPosition(p); d.set([q.x, q.y, q.z, q.w, p.x, p.y, p.z], (i * B.length + k) * 7); }); }
  const nm = path.basename(f, '.fbx'); fs.writeFileSync(`${out}/${nm}.json`, JSON.stringify({ n, bones: B.map(x => x.name), dur: a.duration })); fs.writeFileSync(`${out}/${nm}.f32`, Buffer.from(d.buffer)); console.log(nm, a.duration.toFixed(3), B.length, B.slice(0, 5).map(x => x.name), Array.from(d.slice(0, 7)).map(x => +x.toFixed(2)));
}
