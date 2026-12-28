"""Rocketbox avatar -> clean .blend -> the Model-Storage library's own exporter (FBX, Textures, Source~). Set AVATARS (a folder per avatar) and MODEL_STORAGE, then run with Blender's Python: make.py <out folder> <avatar id>..."""
import sys, glob, os, re, json, math, tempfile, importlib.util
import bpy, mathutils
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from people_list import PEOPLE
SRC = os.environ['AVATARS']; REPO = os.environ['MODEL_STORAGE']
s = importlib.util.spec_from_file_location('blender_export', REPO + '/Assets/ModelCatalog/Editor/blender_export.py'); BX = importlib.util.module_from_spec(s); s.loader.exec_module(BX)
KIND = [('head', 'Head'), ('opac', 'Hair'), ('equ', 'Equipment'), ('pistol', 'Pistol'), ('body', 'Body')]
def build(a, out):
    name = PEOPLE[a][0]; bpy.ops.wm.read_factory_settings(use_empty=True); fbx = glob.glob(f'{SRC}/{a}/*.fbx')[0]; bpy.ops.import_scene.fbx(filepath=fbx)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; me = [o for o in bpy.data.objects if o.type == 'MESH']; assert len(me) == 1, [m.name for m in me]; me = me[0]
    for o in list(bpy.data.objects):
        o.animation_data_clear()
        if o not in (arm, me): bpy.data.objects.remove(o)
    for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    for b in arm.pose.bones: b.matrix_basis.identity()
    # metres, upright, no leftover rotation or scale on either object
    bpy.context.view_layer.update(); mw, aw = me.matrix_world.copy(), arm.matrix_world.copy(); me.parent = None; me.data.transform(mw); me.matrix_world = mathutils.Matrix(); arm.data.transform(aw); arm.matrix_world = mathutils.Matrix(); me.parent = arm; me.matrix_parent_inverse = mathutils.Matrix(); me.matrix_basis = mathutils.Matrix()
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); E = arm.data.edit_bones; f = lambda n: E['Bip01 ' + n]
    for sd in 'LR':  # thighs hang from the pelvis and shoulders from the chest, as Unity's Humanoid rig needs
        for c, p in (('Thigh', 'Pelvis'), ('Clavicle', 'Spine2')): f(f'{sd} {c}').use_connect = False; f(f'{sd} {c}').parent = f(p)
    toe = f('L Toe0').head - f('L Foot').head; bpy.ops.object.mode_set(mode='OBJECT')
    turn = mathutils.Matrix.Rotation(math.atan2(-1, 0) - math.atan2(toe.y, toe.x), 4, 'Z'); turn = mathutils.Matrix.Rotation(round(math.atan2(-1, 0) / (math.pi / 2)) * math.pi / 2 - round(math.atan2(toe.y, toe.x) / (math.pi / 2)) * math.pi / 2, 4, 'Z')
    me.data.transform(turn); arm.data.transform(turn); z = min(v.co.z for v in me.data.vertices); mv = mathutils.Matrix.Translation((0, 0, -z)); me.data.transform(mv); arm.data.transform(mv); me.data.update()
    me.name = me.data.name = name; arm.name = 'Bip01'; arm.data.name = 'Bip01'
    for c in list(me.data.color_attributes): me.data.color_attributes.remove(c)
    td = tempfile.mkdtemp(); old = [m.name for m in me.data.materials]; mats = []
    for i, m in enumerate(list(me.data.materials)):
        kind = next(k for q, k in KIND if q in m.name.lower()); code = re.match(r'[fm]\d+', m.name.lower()).group(0); files = glob.glob(f'{SRC}/{a}/{code}_*.tga'); key = dict(Head='head', Hair='opacity', Equipment='equipment', Pistol='pistol', Body='body')[kind]
        col = [q for q in files if f'_{key}_color' in q]; nrm = [q for q in files if f'_{key}_normal' in q]; assert len(col) == 1, (m.name, files)
        n = bpy.data.materials.new(kind); n.use_nodes = True; T = n.node_tree; bs = T.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .72; bs.inputs['Specular IOR Level'].default_value = .3
        im = Image.open(col[0]); pc = f'{td}/{name}_{kind}_Color.' + ('png' if kind == 'Hair' else 'jpg')
        if kind == 'Hair': im.convert('RGBA').resize((1024, 1024), Image.LANCZOS).save(pc)
        else: im.convert('RGB').save(pc, quality=93, subsampling=0)
        t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pc); T.links.new(t.outputs[0], bs.inputs['Base Color'])
        if kind == 'Hair': T.links.new(t.outputs[1], bs.inputs['Alpha']); n.surface_render_method = 'DITHERED'
        else: n.use_backface_culling = True
        nrm.sort(key=len)
        if nrm:
            pn = f'{td}/{name}_{kind}_Normal.jpg'; Image.open(nrm[0]).convert('RGB').save(pn, quality=93, subsampling=0); q = T.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(pn); q.image.colorspace_settings.name = 'Non-Color'; k = T.nodes.new('ShaderNodeNormalMap'); T.links.new(q.outputs[0], k.inputs['Color']); T.links.new(k.outputs[0], bs.inputs['Normal'])
        me.data.materials[i] = n; mats.append((kind, os.path.basename(pc), bool(nrm)))
    for m in list(bpy.data.materials):
        if m.users == 0: bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.users == 0: bpy.data.images.remove(im)
    d = f'{out}/{name}'; os.makedirs(d, exist_ok=True); r = BX.main(d, name, True); r.update(id=a, name=name, mats=mats, was=old, tris=sum(len(p.vertices) - 2 for p in me.data.polygons), size=[round(x, 3) for x in me.dimensions], bones=len(arm.data.bones)); return r
if __name__ == '__main__':
    out = sys.argv[1]; R = [build(a, out) for a in sys.argv[2:]]; os.makedirs(out + '/_rep', exist_ok=True); [json.dump(r, open(f'{out}/_rep/{r["id"]}.json', 'w')) for r in R]
