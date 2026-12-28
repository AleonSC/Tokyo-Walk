import {createRequire} from 'module'; import fs from 'fs'; const {chromium} = createRequire('/opt/node-tools/')('playwright');
const b = await chromium.launch({args: ['--allow-file-access-from-files']}); const p = await b.newPage(); p.on('console', m => console.log(m.text())); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(new URL('./textures.html', import.meta.url).href); const meta = await p.evaluate(() => build()); fs.mkdirSync('site/tex', {recursive: true});
for (let i = 0; i < meta.layers; i++) { const u = await p.evaluate(i => layers[i].e.toDataURL('image/webp', .9), i); fs.writeFileSync(`site/tex/${i}.webp`, Buffer.from(u.split(',')[1], 'base64')); }
fs.writeFileSync('out/tex.json', JSON.stringify(meta)); console.log('layers', meta.layers, 'items', Object.keys(meta.items).length); await b.close();
