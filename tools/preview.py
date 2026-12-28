"""Copy site/ to out/preview/ with the .bin files as text, for hosts that refuse them."""
import base64, json, pathlib, shutil
S, O = pathlib.Path('site'), pathlib.Path('out/preview'); shutil.rmtree(O, ignore_errors=True); shutil.copytree(S, O)
for f in O.rglob('*.bin'):
    b = f.read_bytes(); n = 1_500_000; f.with_name(f.name + '.json').write_text(json.dumps([base64.b64encode(b[i:i + n]).decode() for i in range(0, len(b), n)], indent=0)); f.unlink()
h = O / 'index.html'; t = h.read_text(); assert '<html lang="en">' in t; h.write_text(t.replace('<html lang="en">', '<html lang="en" data-bin="text">'))
