"""Picture of figures without Unreal: blender -b -P Tools/folk_look.py -- out.png [face|body] name ..."""
import sys, pathlib, math
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'Tools')]
import numpy as np, bpy, struct, json
a = sys.argv[sys.argv.index('--')+1:]; out, view, names = a[0], a[1], a[2:]; PS = []
def read(f):                                                            # .tmesh -> triangles in metres
    b = f.read_bytes(); n = struct.unpack_from('<i', b, 8)[0]; o = 12; M = []
    for _ in range(n): k = struct.unpack_from('<i', b, o)[0]; M.append(b[o+4:o+4+k].decode()); o += 4+k
    def arr(t, k, w):
        nonlocal o
        v = np.frombuffer(b, t, k*w, o).reshape(k, w); o += v.nbytes; return v
    nv = struct.unpack_from('<i', b, o)[0]; o += 4; V = arr('<f4', nv, 3)/100; nt = struct.unpack_from('<i', b, o)[0]; o += 4; T = arr('<i4', nt, 3); N = arr('<f4', nt, 9).reshape(-1, 3, 3); U = arr('<f4', nt, 6).reshape(-1, 3, 2); K = arr('<i4', nt, 1)[:, 0]; return M, V[T][:, ::-1].astype(float), N[:, ::-1].astype(float), U[:, ::-1].astype(float), K
for n in names: PS.append((read(ROOT/f'build/mesh/folk_{n}.tmesh'), np.array(json.loads((ROOT/f'build/folk/{n}.json').read_text())['neck'])))
if view == 'bed':                                                       # sleepers with their bed, seen from above its foot
    for i, n in enumerate(names):
        J = json.loads((ROOT/f'build/folk/{n}.json').read_text()); (MT, P, N, U, K), H = PS[i]; M2, P2, N2, U2, K2 = read(ROOT/f'build/mesh/{J["bed"]}.tmesh'); k = P2[..., 2].min(1) < J['hi'][2]+.10; P2, N2, U2, K2 = P2[k], N2[k], U2[k], K2[k]; PS[i] = ((MT+M2, np.concatenate([P, P2]), np.concatenate([N, N2]), np.concatenate([U, U2]), np.concatenate([K, K2+len(MT)])), H)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; G = ROOT/'Assets/gen/folk'; HC = dict(dark=(.030, .020, .014), brown=(.10, .055, .028), fair=(.34, .21, .10), red=(.23, .075, .025), grey=(.33, .32, .30), white=(.62, .61, .58))
COL = dict(wool_black=(.022, .022, .025), wool_grey=(.13, .13, .125), wool_brown=(.10, .062, .038), wool_navy=(.02, .028, .055), wool_green=(.05, .07, .045), linen=(.75, .74, .70), velvet_green=(.02, .08, .05), velvet_red=(.25, .02, .03), black=(.02, .02, .02), brass=(.8, .55, .2), gilt=(.9, .65, .25))
def mat(n):
    n = n.removeprefix('folk_'); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; f = None; hc = None
    if n[:5] == 'skin_': f = G/f'{n}_c.png'; b.inputs['Roughness'].default_value = .48; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.01, .004, .002)
    elif n[:5] == 'hair_': f = G/f'hair_{n.split("_")[1]}.png'; hc = HC[n.split('_')[2]]
    elif n[:5] == 'brow_': f = G/f'brow_{n.split("_")[1]}.png'; hc = HC[n.split('_')[2]]
    elif n[:9] == 'hairknot_': f = G/'hairknot.png'; hc = HC[n.split('_')[1]]
    elif n[:8] == 'whisker_': b.inputs['Base Color'].default_value = (*HC[n.split('_')[1]], 1); b.inputs['Roughness'].default_value = .5
    elif n == 'lash': f = G/'lash_2.png'
    elif n[:4] == 'eye_': f = G/f'{n}.png'; b.inputs['Roughness'].default_value = .08
    elif n[:5] == 'shoe_': f = G/f'{n}.png'; b.inputs['Roughness'].default_value = .35
    else: b.inputs['Base Color'].default_value = (*COL.get(n, (.3, .25, .2)), 1); b.inputs['Metallic'].default_value = float(n in ('brass', 'gilt')); b.inputs['Roughness'].default_value = .35 if n in ('brass', 'gilt') else .9
    if f:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(f)); s = i.outputs[0]
        if hc: x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(s, x.inputs[6]); x.inputs[7].default_value = (*[min(1, 2*c) for c in hc], 1); s = x.outputs[2]
        t.links.new(s, b.inputs['Base Color'])
        if n[:5] in ('hair_', 'brow_') or n == 'lash': t.links.new(i.outputs[1], b.inputs['Alpha'])
    return m
x = 0; gap = .30 if view == 'face' else 1.35 if view == 'bed' else .80; top = []; A3 = (0,) if view == 'bed' else (0, -.95) if view == 'face' else (-.5,) if view == 'one' else (0, -.9, 2.6)
for p in PS:
    (MT, P, N, U, K), H = p
    for ang in A3:
        o0 = H if view == 'face' else np.zeros(3); Q = (P-o0)*[1, -1, 1]; c, s = math.cos(ang), math.sin(ang); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); Q = Q.reshape(-1, 3)@M.T+[0, x, 0]; NN = (N*[1, -1, 1]).reshape(-1, 3)@M.T; n = len(P); I = np.arange(3*n).reshape(-1, 3)[:, ::-1]
        me = bpy.data.meshes.new('m'); me.from_pydata(Q.tolist(), [], I.tolist()); uv = me.uv_layers.new(); V = U.reshape(-1, 2)[I.ravel()].copy(); V[:, 1] = 1-V[:, 1]; uv.data.foreach_set('uv', V.ravel()); [me.materials.append(mat(k)) for k in MT]; me.polygons.foreach_set('material_index', K); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.normals_split_custom_set(NN[I.ravel()].tolist()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); x += gap
n = x/gap; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.4, .42, .46, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
for loc, e, r in (((3, x*.9+1.5, 2.8), 260, 1.2), ((2.5, -1.5, 2.2), 90, 2)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e*max(1, x/2); l.size = r; o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o); d = np.array([0, x/2, 1.])-loc; from mathutils import Vector; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
ht = .40 if view == 'face' else 2.05; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; wd = gap*n; cam.ortho_scale = max(wd, ht); o = bpy.data.objects.new('c', cam); o.location = (6, (x-gap)/2, .10 if view == 'face' else ht/2-.05); o.rotation_euler = (math.pi/2, 0, math.pi/2); sc.collection.objects.link(o); sc.camera = o; px = 1900/max(wd, .1); sc.render.resolution_x = 1900; sc.render.resolution_y = int(px*ht); sc.view_settings.view_transform = 'AgX'; sc.render.filepath = out
if view == 'bed':
    from mathutils import Vector
    cam.ortho_scale = max(wd, 1.9); sc.render.resolution_y = int(1900/max(wd, 1.9)*2.1); d = Vector((.55, .0, .95)); o.location = Vector((-.05, (x-gap)/2, .65))+d*5; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.render.render(write_still=True)
