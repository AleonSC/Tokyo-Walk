"""Writes the Unity side (materials, import settings, catalog card, licence) for the folders make.py exported, using files already in the library as templates."""
import json, glob, os, re, hashlib, shutil, subprocess, sys
from people_list import PEOPLE
ST, REPO = sys.argv[1], os.environ['MODEL_STORAGE']; M = REPO + '/Assets/Models'; GAME = 'Tokyo Walk'; DATE = '2026-12-27'
rd = lambda p: open(f'{M}/{p}', encoding='utf-8').read()
def wr(p, t): open(p, 'w', encoding='utf-8', newline='\n').write(t)
guid = lambda p: hashlib.md5(('tokyo-walk/' + p).encode()).hexdigest()
setg = lambda t, g: re.sub(r'(?m)^guid: \w+', 'guid: ' + g, t, count=1)
FOLDER, MATM, CARDM = rd('RE4R.meta'), rd('RE4R/Ambulance/Materials/Ambulance.mat.meta'), rd('RE4R/Ambulance/Ambulance.asset.meta')
TC, TN = rd('RE4R/Ambulance/Textures/Ambulance_Color.jpg.meta'), rd('RE4R/Ambulance/Textures/Ambulance_Normal.jpg.meta'); CARD = rd('RE4R/Ambulance/Ambulance.asset'); FBX = rd('1v1 Arena/Heist Guard/Heist Guard.fbx.meta')
MAT = rd('RE4R/Roundabout with statue/Materials/Paint white.mat')
TXT = 'fileFormatVersion: 2\nguid: x\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
LIC = subprocess.run(['git', '-c', 'gc.auto=0', '-C', os.environ['ROCKETBOX'], 'show', 'HEAD:LICENSE.md'], capture_output=True, text=True).stdout.replace('\r', '').strip()
def tex(t, slot, g): return re.sub(rf'(- {slot}:\n        m_Texture: ){{[^}}]*}}', r'\1' + ('{fileID: 2800000, guid: %s, type: 3}' % g if g else '{fileID: 0}'), t)
def mat(kind, col, nrm):
    t = MAT.replace('m_Name: Paint white', 'm_Name: ' + kind); t = tex(tex(t, '_BaseMap', col), '_BumpMap', nrm); t = re.sub(r'_BaseColor: {[^}]*}', '_BaseColor: {r: 1, g: 1, b: 1, a: 1}', t); t = re.sub(r'_Smoothness: [\d.]+', '_Smoothness: ' + dict(Body='0.15', Head='0.3', Hair='0.25', Equipment='0.35', Pistol='0.45')[kind], t)
    if kind == 'Hair': return t.replace('_Cull: 2', '_Cull: 0').replace('_Cutoff: 0.5', '_Cutoff: 0.4')
    return t.replace('  - _ALPHATEST_ON', '  - _NORMALMAP').replace('m_CustomRenderQueue: 2450', 'm_CustomRenderQueue: 2000').replace('RenderType: TransparentCutout', 'RenderType: Opaque').replace('_AlphaClip: 1', '_AlphaClip: 0')
G = f'{M}/{GAME}'; os.makedirs(G, exist_ok=True); wr(G + '.meta', setg(FOLDER, guid('')))
for f in sorted(glob.glob(ST + '/_rep/*.json')):
    r = json.load(open(f)); n = r['name']; d = f'{G}/{n}'; assert not r['error'] and not r['warnings'] and n == PEOPLE[r['id']][0]
    shutil.copytree(f'{ST}/{n}', d, dirs_exist_ok=True); wr(d + '.meta', setg(FOLDER, guid(n))); os.makedirs(d + '/Materials', exist_ok=True)
    for s in ('Textures', 'Materials'): wr(f'{d}/{s}.meta', setg(FOLDER, guid(f'{n}/{s}')))
    for t in r['textures']:
        x = setg(TN if t['kind'] == 'normal' else TC, guid(f'{n}/{t["file"]}'))
        if '_Hair_' in t['file']: x = x.replace('alphaIsTransparency: 0', 'alphaIsTransparency: 1')
        wr(f'{d}/Textures/{t["file"]}.meta', x)
    for kind, col, nrm in r['mats']: wr(f'{d}/Materials/{kind}.mat', mat(kind, guid(f'{n}/{col}'), guid(f'{n}/{n}_{kind}_Normal.jpg') if nrm else None)); wr(f'{d}/Materials/{kind}.mat.meta', setg(MATM, guid(f'{n}/{kind}.mat')))
    ext = '  externalObjects:\n' + ''.join(f'  - first:\n      type: UnityEngine:Material\n      assembly: UnityEngine.CoreModule\n      name: {k}\n    second: {{fileID: 2100000, guid: {guid(f"{n}/{k}.mat")}, type: 2}}\n' for k in sorted(m[0] for m in r['mats']))
    x = re.sub(r'  externalObjects:.*?(?=  materials:\n)', lambda _: ext, FBX, flags=re.S); wr(f'{d}/{n}.fbx.meta', setg(x, guid(f'{n}/fbx')))
    a = '_'.join(w.capitalize() for w in r['id'].split('-')); tags = ['rigged', 'realistic', 'person', 'pedestrian'] + PEOPLE[r['id']][1].split()
    if r['id'].startswith(('chef', 'police')): tags.remove('pedestrian')
    c = re.sub(r'  m_Name: .*?(?=  model:)', lambda _: f'  m_Name: {n}\n  m_EditorClassIdentifier: \n  displayName: {n}\n  game: {GAME}\n  category: Characters\n  tags:\n' + ''.join(f'  - {t}\n' for t in tags) + f'  notes: Microsoft Rocketbox avatar {a}, MIT License (keep LICENSE.txt with it)\n  importedOn: {DATE}\n', CARD, flags=re.S)
    c = re.sub(r'(model: {fileID: \d+, guid: )\w+', lambda m: m[1] + guid(f'{n}/fbx'), c); wr(f'{d}/{n}.asset', c); wr(f'{d}/{n}.asset.meta', setg(CARDM, guid(f'{n}/asset')))
    wr(d + '/LICENSE.txt', f'{n}: "{a}" from the Microsoft Rocketbox avatar library, https://github.com/microsoft/Microsoft-Rocketbox\nChanged for this library: cleaned rig, renamed materials, textures converted.\n\n{LIC}\n'); wr(d + '/LICENSE.txt.meta', setg(TXT, guid(f'{n}/LICENSE')))
