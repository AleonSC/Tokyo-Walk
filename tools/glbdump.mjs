// Turns a (meshopt / quantised) GLB into plain arrays for the Python tools: node tools/glbdump.mjs in.glb outdir
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer';
import fs from 'fs'; import path from 'path';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const [, , out, ...files] = process.argv;
for (const f of files) {
  const d = await io.read(f), r = d.getRoot(), name = path.basename(f, '.glb'), dir = path.join(out, name);
  fs.mkdirSync(dir, { recursive: true });
  if (!process.env.KEEPQ) await d.transform(dequantize());
  const nodes = r.listNodes(), idx = new Map(nodes.map((n, i) => [n, i])), mats = r.listMaterials(), tex = r.listTextures(), meshes = r.listMeshes(), skins = r.listSkins();
  const J = { nodes: nodes.map(n => ({ name: n.getName(), t: n.getTranslation(), r: n.getRotation(), s: n.getScale(), c: n.listChildren().map(c => idx.get(c)), mesh: meshes.indexOf(n.getMesh()), skin: skins.indexOf(n.getSkin()) })),
    skins: skins.map((s, i) => { s.getInverseBindMatrices() && fs.writeFileSync(`${dir}/ibm${i}.f32`, Buffer.from(new Float32Array(s.getInverseBindMatrices().getArray()).buffer)); return s.listJoints().map(j => idx.get(j)); }),
    materials: mats.map(m => ({ name: m.getName(), color: m.getBaseColorFactor(), rough: m.getRoughnessFactor(), metal: m.getMetallicFactor(), emissive: m.getEmissiveFactor(), alpha: m.getAlphaMode(), cut: m.getAlphaCutoff(), ds: m.getDoubleSided(), tex: tex.indexOf(m.getBaseColorTexture()), nrm: tex.indexOf(m.getNormalTexture()), emt: tex.indexOf(m.getEmissiveTexture()), orm: tex.indexOf(m.getMetallicRoughnessTexture()), ext: m.listExtensions().map(e => e.extensionName) })),
    textures: tex.map((t, i) => { const e = (t.getMimeType() || '').split('/')[1]; t.getImage() && fs.writeFileSync(`${dir}/tex${i}.${e}`, t.getImage()); return { file: `tex${i}.${e}`, size: t.getSize() }; }),
    meshes: [], animations: [] };
  meshes.forEach((m, mi) => J.meshes.push(m.listPrimitives().map((p, pi) => { const o = { mode: p.getMode(), mat: mats.indexOf(p.getMaterial()), targets: p.listTargets().length, attr: {} };
    const w = (n, a, T) => { const b = `${mi}_${pi}_${n}.${T === Float32Array ? 'f32' : 'u32'}`; const src = a.getArray(), el = a.getElementSize(); let arr;
      if (T === Float32Array) { arr = new Float32Array(a.getCount() * el); const t = []; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, t); for (let k = 0; k < el; k++) arr[i * el + k] = t[k]; } } else arr = new T(src);
      fs.writeFileSync(`${dir}/${b}`, Buffer.from(arr.buffer)); o.attr[n] = [b, el]; };
    p.listSemantics().forEach(s => w(s, p.getAttribute(s), /JOINTS/.test(s) ? Uint32Array : Float32Array)); p.getIndices() && w('index', p.getIndices(), Uint32Array); return o; })));
  r.listAnimations().forEach((a, ai) => J.animations.push({ name: a.getName(), ch: a.listChannels().map((c, ci) => { const s = c.getSampler(); const T = `a${ai}_${ci}`; const g = (x) => { const e = x.getElementSize(), n = x.getCount(), o = new Float32Array(n * e), t = []; for (let i = 0; i < n; i++) { x.getElement(i, t); for (let k = 0; k < e; k++) o[i * e + k] = t[k]; } return Buffer.from(o.buffer); };
    fs.writeFileSync(`${dir}/${T}_t.f32`, g(s.getInput())); fs.writeFileSync(`${dir}/${T}_v.f32`, g(s.getOutput())); return { node: idx.get(c.getTargetNode()), path: c.getTargetPath(), f: T, interp: s.getInterpolation() }; }) }));
  fs.writeFileSync(`${dir}/scene.json`, JSON.stringify(J));
  console.log(name, 'nodes', nodes.length, 'mats', mats.map(m => m.getName() + ':' + m.getAlphaMode()).join(','), 'tex', J.textures.map(t => t.file + t.size).join(' '), 'tris', J.meshes.flat().map(p => p.targets + 't'), 'anims', J.animations.map(a => a.name + a.ch.length).join(','));
}
