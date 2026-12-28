"""Render the exported FBX files (as another program would open them): standing, posed, face."""
import sys, os, math, glob, bpy, mathutils
out = sys.argv[1]; flip = os.environ.get('FLIP') == '1'
for name in sys.argv[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{out}/{name}/{name}.fbx'); sc = bpy.context.scene; arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; me = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    bpy.context.view_layer.update(); print('CHK', name, 'arm', [round(x, 3) for x in arm.matrix_world.to_scale()], [round(math.degrees(x), 1) for x in arm.matrix_world.to_euler()], 'dim', [round(x, 2) for x in me.dimensions], 'minz', round(min((me.matrix_world @ v.co).z for v in me.data.vertices), 3), 'mats', [(m.name, sorted(os.path.basename(n.image.filepath) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image)) for m in me.data.materials], 'parents', arm.data.bones['Bip01 L Thigh'].parent.name, arm.data.bones['Bip01 R Clavicle'].parent.name, 'unweighted', sum(1 for v in me.data.vertices if sum(g.weight for g in v.groups) < .5), 'missing', [i.name for i in bpy.data.images if not i.has_data and i.size[0] == 0])
    for m in me.data.materials:
        if m.name.startswith('Hair'):
            T = m.node_tree; t = [n for n in T.nodes if n.type == 'TEX_IMAGE'][0]; T.links.new(t.outputs[1], T.nodes['Principled BSDF'].inputs['Alpha'])
        if flip:
            T = m.node_tree
            for n in [n for n in T.nodes if n.type == 'NORMAL_MAP']: n.convention = 'DIRECTX' if hasattr(n, 'convention') else n.convention
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.view_settings.view_transform = 'Standard'
    L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = 3; L.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(L); C = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(C); sc.camera = C; C.data.type = 'ORTHO'
    def shot(tag, at, ang, size, W, H): C.data.ortho_scale = size; r = 6; a = math.radians(ang); C.location = (at[0] + math.sin(a) * r, at[1] - math.cos(a) * r, at[2]); C.rotation_euler = (math.pi / 2, 0, a); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = f'{out}/_rep/{name}_{tag}.jpg'; sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
    shot('front', (0, 0, .93), 0, 1.95, 300, 420); shot('face', (0, 0, me.dimensions[2] * .93 if me.dimensions[2] > 1.2 else 1.65), 25, .42, 300, 300)
    P = arm.pose.bones; ax = lambda b, wax, deg: (setattr(P['Bip01 ' + b], 'matrix', mathutils.Matrix.Translation(P['Bip01 ' + b].matrix.translation) @ mathutils.Matrix.Rotation(math.radians(deg), 4, wax) @ mathutils.Matrix.Translation(-P['Bip01 ' + b].matrix.translation) @ P['Bip01 ' + b].matrix), bpy.context.view_layer.update())
    inv = arm.matrix_world.inverted().to_3x3(); X, Y = inv @ mathutils.Vector((1, 0, 0)), inv @ mathutils.Vector((0, 1, 0))
    ax('L UpperArm', Y, 42); ax('R UpperArm', Y, -42); ax('L UpperArm', X, -28); ax('R UpperArm', X, 28); ax('L Forearm', X, -35); ax('L Thigh', X, 28); ax('R Thigh', X, -28); ax('R Calf', X, 30); ax('L Calf', X, 22)
    shot('pose', (0, 0, .93), 50, 1.95, 300, 420)
