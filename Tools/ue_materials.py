"""Editor script: import textures and build /Game/Mat. Run through Tools/ue.sh py Tools/ue_materials.py"""
import unreal, pathlib, glob, os, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
EAL, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools(); X = unreal
def tex(path, name, srgb, normal=False, mask=False):
    dst = f'/Game/Tex/{name}'
    f = ROOT/f'Unreal/Content/Tex/{name}.uasset'; stale = f.exists() and pathlib.Path(path).exists() and pathlib.Path(path).stat().st_mtime > f.stat().st_mtime
    if stale or not EAL.does_asset_exist(dst):
        t = X.AssetImportTask(); t.filename = str(path); t.destination_path = '/Game/Tex'; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False; AT.import_asset_tasks([t])
    a = EAL.load_asset(dst)
    if a is None: X.log_error(f'TEX MISSING {path}'); return None
    a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', X.TextureCompressionSettings.TC_NORMALMAP if normal else X.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP if mask else X.TextureCompressionSettings.TC_DEFAULT if srgb else X.TextureCompressionSettings.TC_MASKS); 
    if mask: a.set_editor_property('mip_gen_settings', X.TextureMipGenSettings.TMGS_NO_MIPMAPS); a.set_editor_property('address_x', X.TextureAddress.TA_CLAMP); a.set_editor_property('address_y', X.TextureAddress.TA_CLAMP); a.set_editor_property('filter', X.TextureFilter.TF_NEAREST)
    EAL.save_loaded_asset(a, True); return a
def ambient(n):
    d = ROOT/'Assets/tex'/n; f = lambda k: d/f'{n}_{k}.jpg'
    return [tex(f(k), f'T_{n}_{s}', k == 'Color', k == 'NormalDX') if f(k).exists() else None for k, s in (('Color', 'C'), ('NormalDX', 'N'), ('Roughness', 'R'))]
def own(n): d = ROOT/'Assets/gen'; return [tex(d/f'{n}_{k}.png', f'T_{n}_{k}', k == 'c', k == 'n') for k in 'cnr']
def fresh(name, cls, fac):
    p = f'/Game/Mat/{name}'
    if EAL.does_asset_exist(p): a = EAL.load_asset(p); return a, False
    return AT.create_asset(name, '/Game/Mat', cls, fac), True
def material(name):
    m, new = fresh(name, X.Material, X.MaterialFactoryNew())
    if not new: MEL.delete_all_material_expressions(m)
    return m
class B:                                                               # small graph helper
    def __init__(s, m): s.m = m; s.y = 0
    def e(s, cls, **k):
        n = MEL.create_material_expression(s.m, getattr(X, 'MaterialExpression'+cls), -600, s.y); s.y += 90
        for a, b in k.items(): n.set_editor_property(a, b)
        return n
    def scalar(s, n, v): return s.e('ScalarParameter', parameter_name=n, default_value=v)
    def vec(s, n, v): return s.e('VectorParameter', parameter_name=n, default_value=X.LinearColor(*v))
    def texp(s, n, t, st, uv=None):
        k = s.e('TextureSampleParameter2D', parameter_name=n, texture=t, sampler_type=st)
        if uv: MEL.connect_material_expressions(uv[0], uv[1], k, 'UVs')
        return k
    def texo(s, t): return s.e('TextureObject', texture=t)
    def custom(s, code, out, **ins):
        n = s.e('Custom', code=code, output_type=out); L = []
        for i in ins: c = X.CustomInput(); c.set_editor_property('input_name', i); L.append(c)
        n.set_editor_property('inputs', L)
        for i, v in ins.items():
            o = v if isinstance(v, tuple) else (v, ''); ok = MEL.connect_material_expressions(o[0], o[1], n, i)
            if not ok: X.log_error(f'connect failed {s.m.get_name()} {i}')
        return n
    def out(s, n, prop, pin=''):
        if not MEL.connect_material_property(n, pin, getattr(X.MaterialProperty, 'MP_'+prop)): X.log_error(f'prop failed {s.m.get_name()} {prop}')
    def mpc(s, n): return s.e('CollectionParameter', collection=MPC, parameter_name=n)
    def done(s, **k):
        for a, b in k.items(): s.m.set_editor_property(a, b)
        MEL.recompile_material(s.m); EAL.save_loaded_asset(s.m, True)
F1, F2, F3, F4 = [getattr(X.CustomMaterialOutputType, f'CMOT_FLOAT{i}') for i in (1, 2, 3, 4)]; SC, SN, SM = X.MaterialSamplerType.SAMPLERTYPE_COLOR, X.MaterialSamplerType.SAMPLERTYPE_NORMAL, X.MaterialSamplerType.SAMPLERTYPE_MASKS
MPC, new = fresh('MPC_Ship', X.MaterialParameterCollection, X.MaterialParameterCollectionFactoryNew())
if new:
    P = []
    for n, v in (('Power', 1.), ('Time', 0.), ('Wind', 0.)): p = X.CollectionScalarParameter(); p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', v); P.append(p)
    MPC.set_editor_property('scalar_parameters', P); V = []
    for n, v in (('SeaUp', (0, 0, 1, 1050)), ('CutPlane', (0, 0, 0, 0))): p = X.CollectionVectorParameter(); p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', X.LinearColor(*v)); V.append(p)
    MPC.set_editor_property('vector_parameters', V); EAL.save_loaded_asset(MPC, True)
A0 = ambient('Metal038'); HP = own('hullplate')
for t in ('ripple_n', 'swell_n'): tex(ROOT/f'Assets/gen/{t}.png', f'T_{t}', False, True)
tex(ROOT/'Assets/gen/foam.png', 'T_foam', False); tex(ROOT/'Assets/gen/stars.png', 'T_stars', True); tex(ROOT/'Assets/gen/hullmask.png', 'T_hullmask', False, mask=True)
# ---- base surface: UVs in metres; wet and darker just below/above the local sea level
def base(name, two_sided=False):
    m = material(name); b = B(m); uv = b.e('TextureCoordinate'); s = b.custom('return UV*S.xy;', F2, UV=uv, S=(b.vec('Tiling', (1, 1, 0, 0)), 'RGB')); c = b.texp('Color', A0[0], SC, (s, '')); n = b.texp('Normal', A0[1], SN, (s, '')); r = b.texp('Rough', A0[2], SM, (s, ''))
    col = b.custom('float l=dot(C,float3(.3,.59,.11)); return saturate(lerp(C,l.xxx,Desat)*Tint*Gain);', F3, C=(c, 'RGB'), Desat=b.scalar('Desat', 0), Tint=(b.vec('Tint', (1, 1, 1, 1)), 'RGB'), Gain=b.scalar('Gain', 1)); b.out(col, 'BASE_COLOR')
    b.out(b.custom('return saturate(R*M+A);', F1, R=(r, 'R'), M=b.scalar('RoughMul', 1), A=b.scalar('RoughAdd', 0)), 'ROUGHNESS'); b.out(b.custom('return normalize(float3(N.xy*S,N.z));', F3, N=(n, 'RGB'), S=b.scalar('NormalStrength', 1)), 'NORMAL'); b.out(b.scalar('Metal', 0), 'METALLIC'); b.out(b.scalar('Spec', .5), 'SPECULAR')
    b.done(two_sided=two_sided, used_with_nanite=True, used_with_instanced_static_meshes=True); return m
MB = base('M_Base'); MB2 = base('M_Base2', True)
m = material('M_Hull'); b = B(m); uv = b.e('TextureCoordinate'); s = b.custom('return UV*float2(1/9.,1/3.6);', F2, UV=uv); c = b.texp('Color', HP[0], SC, (s, '')); n = b.texp('Normal', HP[1], SN, (s, '')); r = b.texp('Rough', HP[2], SM, (s, '')); lp = b.e('LocalPosition') if hasattr(X, 'MaterialExpressionLocalPosition') else b.e('PreSkinnedPosition')
b.out(b.custom('float h=P.z; float3 k=h<1070 ? float3(.16,.028,.02) : float3(.012,.0125,.014); return k*(.6+.5*C.r);', F3, P=lp, C=(c, 'RGB')), 'BASE_COLOR'); b.out(b.custom('return P.z<1070 ? .75 : R*.75;', F1, P=lp, R=(r, 'R')), 'ROUGHNESS'); b.out(n, 'NORMAL', 'RGB'); b.done(used_with_nanite=True, used_with_instanced_static_meshes=True)
# ---- emissive: lamps and lit ports follow the ship's electric supply
m = material('M_Glow'); b = B(m); b.out(b.custom('return T*G*P*(1-R*pow(F,.8));', F3, R=b.scalar('Round', .6), F=b.e('Fresnel', exponent=1.0, base_reflect_fraction=.0), T=(b.vec('Tint', (1, .62, .30, 1)), 'RGB'), G=b.scalar('Glow', 20), P=b.mpc('Power')), 'EMISSIVE_COLOR'); b.out(b.vec('Base', (.6, .55, .45, 1)), 'BASE_COLOR', 'RGB'); b.out(b.scalar('RoughAdd', .15), 'ROUGHNESS'); b.done(used_with_nanite=True, used_with_instanced_static_meshes=True); MG = m
def inst(name, parent, scal={}, vec={}, tx={}):
    a, _ = fresh(name, X.MaterialInstanceConstant, X.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(a, parent)
    for k, v in scal.items(): MEL.set_material_instance_scalar_parameter_value(a, k, v)
    for k, v in vec.items(): MEL.set_material_instance_vector_parameter_value(a, k, X.LinearColor(*v, 1) if len(v) == 3 else X.LinearColor(*v))
    for k, v in tx.items():
        if v: MEL.set_material_instance_texture_parameter_value(a, k, v)
    EAL.save_loaded_asset(a, True)
# name: set, metres per tile, tint, gain, desat, rough mul, rough add, metal, normal strength
W = (1, 1, 1); PW = 'Wallpaper001A'
T = dict(panel_white=('paint', 1.2, (0.83, 0.805, 0.73), 1, 0, 1, .02, 0, 1), trim_white=('paint', 1.2, (0.86, 0.84, 0.78), 1, 0, 1, .02, 0, 1), ceil_white=(PW, 1, (.86, .85, .80), 1, 1, .8, 0, 0, .5), steel_white=('paint', 1.2, (0.8, 0.8, 0.74), 1, 0, 1, .02, 0, 1), steel_grey=('paint', 1.2, (0.27, 0.29, 0.28), 1, 0, 1, .02, 0, 1), steel_dark=('Metal038', 2.2, (.055, .052, .05), 3, 1, .9, .12, .1, 1), hull_white=('paint', 1.2, (0.82, 0.82, 0.78), 1, 0, 1, .02, 0, 1), hull_black=('Metal038', 2, (.012, .0125, .014), 3, 1, .6, .15, 0, .5), paint_white=('Metal038', 1, (.82, .82, .78), 3.2, 1, .6, .1, 0, .3), coaming=('Metal038', 1.6, (.78, .78, .72), 3, 1, .7, .15, 0, .6), roof=('Metal038', 2, (.52, .50, .45), 3, 1, .9, .2, 0, .8),
    oak=('Wood058', 1.5, (.80, .55, .33), .72, 0, .55, 0, 0, .6), mahogany=('Wood066', 1.4, (.85, .62, .55), .8, 0, .7, 0, 0, .6), walnut=('Wood060', 1.4, (1, .85, .7), .9, 0, .6, 0, 0, .5), teak=('Wood058', 1.2, (.85, .50, .26), .8, 0, .7, 0, 0, .8), pine=('Wood095', 1.6, (.95, .85, .68), .9, 0, .8, 0, 0, 1), parquet=('WoodFloor070', 1.6, W, 1, 0, 1, 0, 0, 1),
    carpet_red=('Fabric026', .8, (.55, .30, .30), .7, .1, 1, .2, 0, .8), carpet_green=('Fabric028', .9, (.28, .42, .28), .9, .5, 1, .2, 0, .8), carpet_blue=('Fabric022', .8, (.6, .7, .9), .8, .1, 1, .2, 0, .8), tile_white=('Tiles107', 1.1, (.95, .95, .92), 1, .3, 1, 0, 0, 1), tile_red=('Tiles107', .9, (.36, .10, .06), 1, 1, 1.2, .1, 0, 1), tile_blue=('Tiles133A', .8, (.10, .33, .42), 1, 1, 1, 0, 0, 1), tile_turk=('Tiles131', 1.0, (.55, .85, .85), .9, .15, .9, 0, 0, 1), marble=('Marble012', 1.6, W, .95, 0, 1, 0, 0, 1), marble_dark=('Marble016', 1.6, W, 1, 0, 1, 0, 0, 1),
    floor_steel=('DiamondPlate009', 2.0, (.42, .41, .39), 1.3, .8, .8, .04, .85, 1.8), iron=('Metal046B', 1, (.10, .10, .10), 2, 1, 1, .1, .7, 1), brass=(PW, .8, (.86, .62, .27), 1, 1, .42, .10, 1, .25), bronze=('Metal048C', 2, (.75, .52, .32), 1, .2, 1.3, .1, 1, 1), gilt=('Metal048C', .6, (1, .85, .5), 1.1, .1, 1, .08, 1, .6), gold=('Metal038', 2, (.62, .42, .07), 3, 1, .6, .15, 0, .4), steel=('Metal048C', 1.4, (.62, .62, .64), 1.1, 1, 1.1, .08, 1, 1), rust=('Metal025', 1.5, W, .8, 0, 1, .1, .2, 1), funnel=('Metal038', 3, (.60, .36, .13), 3, 1, .8, .2, 0, .8), coal=('Tiles093', 1.4, (.05, .05, .055), 1, 1, .8, 0, 0, 1.6),
    kraft=(PW, .4, (.36, .24, .13), 1, 1, .9, .1, 0, .6), paint_red=(PW, 1, (.40, .035, .025), 1, 1, .45, .05, 0, .4), cable=(PW, .5, (.030, .030, .032), 1, 1, .7, .15, 0, .3), galvan=('Metal048C', 1.2, (.50, .52, .53), 1.0, 1, 1.3, .22, .9, .8),
    timber=('Wood058', 1.2, (.30, .19, .12), .8, 0, .8, 0, 0, 1), cabbage=(PW, .6, (.24, .40, .14), 1, 1, .6, .08, 0, .25), cloth_blue=('Fabric045', .5, (.09, .15, .27), 1, 1, 1, .1, 0, 1), cloth_red=('Fabric045', .5, (.38, .09, .07), 1, 1, 1, .1, 0, 1),
    skin=(PW, .6, (.56, .36, .27), 1, 1, .55, .08, 0, .25), hair=('Fabric045', .12, (.055, .033, .020), 1, 1, .8, .05, 0, 1), **{f'wool_{n}': ('Fabric045', .45, c, 1, 1, 1, .12, 0, 1) for n, c in (('black', (.022, .022, .025)), ('brown', (.10, .062, .038)), ('grey', (.13, .13, .125)), ('navy', (.022, .030, .055)), ('green', (.045, .065, .045)))},
    linen=('Fabric082A', .5, (.82, .81, .76), 1, 1, 1, .1, 0, 1), blanket=('Fabric045', .5, (.55, .50, .42), .9, .6, 1, .1, 0, 1), blanket_red=('Fabric045', .5, (.45, .07, .06), 1, 1, 1, .1, 0, 1), canvas=('Fabric062', .4, (.80, .77, .68), 1, .6, 1, .1, 0, 1), cork=('Fabric062', .4, (.50, .34, .19), 1, .5, 1, .1, 0, 1), velvet_red=('Fabric028', .6, (.40, .055, .050), 1, 1, 1, .1, 0, .6), velvet_green=('Fabric028', .6, (.22, .40, .24), 1, .5, 1, .1, 0, .6), leather_red=('Leather011', .7, W, .9, 0, 1, 0, 0, 1), leather_green=('Leather031', .7, (.6, 1, .65), 1.4, 0, 1, 0, 0, 1), wicker=('Wicker008A', .35, W, .9, 0, 1, 0, 0, 1), rope=('Rope001', .12, W, .9, 0, 1, 0, 0, 1), ice=('Snow006', 9, (.80, .90, .98), .95, .4, .5, .1, 0, 1), china=(PW, 1, (.85, .84, .80), 1, 1, .12, .02, 0, 0), bone=(PW, 1, (.78, .71, .56), 1, 1, .30, .06, 0, 0), porcelain=(PW, 1, (.88, .88, .86), 1, 1, .15, .02, 0, 0), black=(PW, 1, (.015, .015, .016), 1, 1, .5, 0, 0, .2), paper=(PW, .5, (.72, .66, .52), 1, 1, 1, 0, 0, .4), copper=(PW, .8, (.84, .42, .26), 1, 1, .5, .12, 1, .35), silver=(PW, .8, (.90, .88, .84), 1, 1, .35, .07, 1, .2), curtain_red=('Fabric026', .5, (.62, .22, .20), .8, 0, 1, .1, 0, .8), curtain_green=('Fabric028', .5, (.24, .38, .24), 1, .5, 1, .1, 0, .8), fat=('Marble012', .35, (.78, .64, .48), 1, .5, 1, .1, 0, .3), **{f'book_{n}': ('Leather031', .20, c, 6.5, 1, 1, .05, 0, .55) for n, c in (('red', (.33, .035, .028)), ('green', (.045, .135, .065)), ('blue', (.040, .070, .175)), ('tan', (.56, .33, .15)), ('black', (.045, .040, .037)), ('brown', (.23, .095, .042)))}, page=(PW, .3, (.68, .60, .44), 1, 1, .9, .1, 0, .2), club_red=('Leather031', .30, (.26, .040, .030), 4.6, 1, .95, .02, 0, .7), club_green=('Leather031', .30, (.050, .125, .060), 4.6, 1, .95, .02, 0, .7), satin=('Wood095', .8, (.95, .78, .50), 1, 1, .7, .05, 0, .3), nickel=(PW, .6, (.66, .64, .60), 1, 1, .30, .06, 1, .15), stem=(PW, .3, (.05, .12, .03), 1, 1, .6, .15, 0, .4), **{f'petal_{n}': (PW, .06, c, 1, 1, .7, .25, 0, .5) for n, c in (('red', (.30, .008, .014)), ('pink', (.72, .26, .28)), ('white', (.80, .77, .66)), ('yellow', (.78, .52, .12)))}, safe_green=(PW, .8, (.016, .045, .030), 1, 1, .32, .03, 0, .15), blotting=(PW, .3, (.42, .30, .27), 1, 1, .9, .1, 0, .6), car_red=(PW, .5, (.20, .012, .016), 1, 1, .20, .02, 0, .15), car_black=(PW, .5, (.012, .012, .014), 1, 1, .16, .02, 0, .12), car_cream=(PW, .5, (.62, .52, .32), 1, 1, .35, .04, 0, .2), car_tyre=(PW, .4, (.42, .41, .38), 1, 1, .9, .3, 0, .6), felt=('Fabric045', .10, (.020, .019, .019), 1, 1, 1, .15, 0, .25), leather_black=('Leather031', .22, (.050, .046, .044), 1.2, 1, .62, .02, 0, .5), hide_tan=('Leather031', .30, (.56, .30, .13), 3.6, 1, .85, .02, 0, .6), hide_dark=('Leather031', .30, (.24, .115, .055), 2.2, 1, .8, .02, 0, .6), sackcloth=('Fabric045', .16, (.60, .50, .34), 1, 1, 1, .15, 0, .8), oilskin=(PW, .7, (.62, .46, .10), 1, 1, .42, .05, 0, .5), leather_brown=('Leather031', .24, (.42, .22, .11), 1.3, 1, 1, .02, 0, 1), hatbox=('Fabric045', .4, (.62, .52, .36), 1, .8, 1, .1, 0, .5), crust=('Fabric062', .5, (.62, .36, .14), 1, 1, 1, .1, 0, 1), meat=('Marble012', .5, (.33, .060, .045), .9, .6, 1, .25, 0, .3), enamel_red=(PW, 1, (.42, .035, .025), 1, 1, .3, .05, 0, .2), enamel_green=(PW, 1, (.05, .16, .09), 1, 1, .35, .05, 0, .2), enamel_blue=(PW, 1, (.03, .08, .30), 1, 1, .3, .05, 0, .2), brick=('Tiles107', .6, (.42, .28, .20), 1, 1, 1.5, .3, 0, 1))
two = {'curtain_red', 'curtain_green', 'canvas', 'linen', 'paper', 'blanket', 'blanket_red'}
for n, (st, sz, ti, ga, de, rm, ra, me, ns) in T.items(): t = own('paint') if st == 'paint' else ambient(st); inst('MI_'+n, MB2 if n in two else MB, dict(Gain=ga, Desat=de, RoughMul=rm, RoughAdd=ra, Metal=me, NormalStrength=ns), dict(Tiling=(1/sz, 1/sz, 0), Tint=ti), dict(Color=t[0], Normal=t[1], Rough=t[2]))
sys.path.insert(0, str(ROOT/'Tools')); import gen_pat
for n, sz in (('lino_tile', .9), ('tile_checker', 1.2), ('trellis', .5), *gen_pat.SIZES.items()): t = own(n); inst('MI_'+n, MB, dict(RoughMul=1, Gain=2.1 if n in ('lino_red', 'lino_green', 'lino_blue') else 1), dict(Tiling=(1/sz, 1/sz, 0)), dict(Color=t[0], Normal=t[1], Rough=t[2]))
for n, k, sz in (('bagcloth_red', 'axm_red', .30), ('bagcloth_green', 'axm_green', .30), ('brocade_gold', 'damask_gold', .34), ('brocade_blue', 'paper_blue', .26)): t = own(k); inst('MI_'+n, MB, dict(RoughMul=.9, RoughAdd=.12, Gain=.8, NormalStrength=1.2), dict(Tiling=(1/sz, 1/sz, 0)), dict(Color=t[0], Normal=t[1], Rough=t[2]))      # woven covers
import gen_planks
for n, k, ti in (('deck', 'deckplank', W), ('floor_pine', 'floorplank', W), ('steel_rw', 'bulkhead', (.80, .80, .74)), ('steel_rg', 'bulkhead', (.27, .29, .28))): t = own(k); a, b_ = gen_planks.SIZE[k]; inst('MI_'+n, MB, dict(Gain=1, RoughMul=1, RoughAdd=0, NormalStrength=1, Desat=0), dict(Tiling=(1/a, 1/b_, 0), Tint=ti), dict(Color=t[0], Normal=t[1], Rough=t[2]))   # laid planks, fore and aft
inst('MI_hull_side', EAL.load_asset('/Game/Mat/M_Hull'))
inst('MI_port_out', MG, dict(Glow=2.6, RoughAdd=.05), dict(Tint=(1, .60, .28), Base=(.02, .02, .02))); inst('MI_port_in', MB, dict(Gain=1, Desat=1, RoughMul=0, RoughAdd=.04, NormalStrength=0), dict(Tint=(.004, .005, .007)), dict(Color=ambient(PW)[0]))
inst('MI_mirror', MB, dict(Gain=1, Desat=1, RoughMul=0, RoughAdd=.03, NormalStrength=0, Metal=1), dict(Tint=(.88, .89, .88)), dict(Color=ambient(PW)[0])); inst('MI_glassy', MB, dict(Gain=1, Desat=1, RoughMul=0, RoughAdd=.05, NormalStrength=0, Metal=.6), dict(Tint=(.75, .76, .78)), dict(Color=ambient(PW)[0])); inst('MI_bottle', MB, dict(Gain=1, Desat=1, RoughMul=0, RoughAdd=.05, NormalStrength=0), dict(Tint=(.015, .035, .015)), dict(Color=ambient(PW)[0])); [inst('MI_bottle_'+n, MB, dict(Gain=1, Desat=1, RoughMul=0, RoughAdd=.05, NormalStrength=0), dict(Tint=c), dict(Color=ambient(PW)[0])) for n, c in (('amber', (.045, .014, .0025)), ('brown', (.045, .018, .006)), ('dark', (.010, .010, .008)), ('clear', (.20, .23, .23)), ('yellow', (.13, .075, .006)))]; inst('MI_leaf', MB2, dict(Gain=1, Desat=1, RoughMul=.5, RoughAdd=.1, NormalStrength=.5), dict(Tint=(.05, .13, .03)), dict(Color=ambient(PW)[0]))
[inst('MI_'+n, MB, dict(Gain=.9, RoughMul=.5, RoughAdd=.05, NormalStrength=.0), dict(Tiling=(1, 1, 0)), dict(Color=tex(ROOT/f'Assets/gen/{n}.png', f'T_{n}', True))) for n in ('signs', 'prints', 'paintings', 'papers')]
m = material('MI_labels'); b = B(m); uv = b.e('TextureCoordinate'); c = b.texp('Color', tex(ROOT/'Assets/gen/labels.png', 'T_labels', True), SC, (uv, '')); b.out(b.custom('return C.rgb*.55;', F3, C=(c, 'RGB')), 'BASE_COLOR'); b.out(c, 'OPACITY_MASK', 'A'); b.out(b.scalar('Rough', .75), 'ROUGHNESS'); b.done(blend_mode=X.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.42, used_with_nanite=True, used_with_instanced_static_meshes=True)      # lettering and stickers
m = material('M_Crystal'); b = B(m); fr = b.e('Fresnel', exponent=3.0, base_reflect_fraction=.06); b.out(b.custom('return float3(.75,.80,.80);', F3, X=fr), 'BASE_COLOR'); b.out(b.custom('return saturate(.10+.75*F);', F1, F=fr), 'OPACITY'); b.out(b.scalar('RoughAdd', .04), 'ROUGHNESS'); b.out(b.scalar('Spec', 1.), 'SPECULAR'); b.done(blend_mode=X.BlendMode.BLEND_TRANSLUCENT, translucency_lighting_mode=X.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING, two_sided=False, used_with_instanced_static_meshes=True); inst('MI_crystal', m)
inst('MI_painting', MB, dict(Gain=1, RoughMul=.4), dict(Tiling=(1, 1, 0)), dict(Color=tex(ROOT/'Assets/gen/painting.png', 'T_painting', True))); inst('MI_fire_dim', MG, dict(Glow=9), dict(Tint=(1, .20, .02), Base=(.03, .02, .02))); inst('MI_dome_glass', MG, dict(Glow=.45), dict(Tint=(1, .80, .56), Base=(.5, .5, .46))); inst('MI_dome_out', MG, dict(Glow=.05), dict(Tint=(1, .80, .56), Base=(.5, .5, .46))); inst('MI_lamp_red', MG, dict(Glow=30), dict(Tint=(1, .02, .01))); inst('MI_lamp_green', MG, dict(Glow=30), dict(Tint=(.01, 1, .25)))
m = material('M_Clock'); b = B(m); uv = b.e('TextureCoordinate'); c = b.texp('Color', tex(ROOT/'Assets/gen/clockface.png', 'T_clockface', True), SC, (uv, '')); b.out(b.custom('''float2 p=(UV-.5)*2; p.y=-p.y; float3 K=C; float am=6.2831853*frac(T/60), ah=6.2831853*frac(T/720); float e=fwidth(p.x)+.004;
for(int i=0;i<2;i++){ float a=i?am:ah, L=i?.86:.56, W=i?.030:.045; float2 d=float2(sin(a),cos(a)); float t=dot(p,d), s=abs(p.x*d.y-p.y*d.x); float w=W*(t<0?1:saturate(1.25-t/L)+.10)+(abs(t-L*.72)<.09?.035*(1-pow((t-L*.72)/.09,2)):0); float k=smoothstep(w+e,w-e,s)*step(-.16,t)*step(t,L); K=lerp(K,float3(.012,.012,.014),k); }
return lerp(K,float3(.35,.24,.08),smoothstep(.055+e,.055-e,length(p)));''', F3, UV=uv, C=(c, 'RGB'), T=b.mpc('Time')), 'BASE_COLOR'); b.out(b.scalar('RoughAdd', .18), 'ROUGHNESS'); b.done(used_with_nanite=True, used_with_instanced_static_meshes=True); inst('MI_clockface', m)
m = material('M_GlowTex'); b = B(m); uv = b.e('TextureCoordinate'); c = b.texp('Color', tex(ROOT/'Assets/gen/glasswin.png', 'T_glasswin', True), SC, (uv, '')); b.out(b.custom('return pow(C,1.25)*G*P;', F3, C=(c, 'RGB'), G=b.scalar('Glow', 1.6), P=b.mpc('Power')), 'EMISSIVE_COLOR'); b.out(b.custom('return C*.35;', F3, C=(c, 'RGB')), 'BASE_COLOR'); b.out(b.scalar('RoughAdd', .12), 'ROUGHNESS'); b.done(used_with_nanite=True, used_with_instanced_static_meshes=True); inst('MI_glasswin', m)
inst('MI_rocket', MG, dict(Glow=900), dict(Tint=(.9, .95, 1))); inst('MI_lamp', MG, dict(Glow=40), dict(Tint=(1, .66, .34))); inst('MI_lamp_dim', MG, dict(Glow=8), dict(Tint=(1, .60, .28))); inst('MI_heat', MG, dict(Glow=2.2), dict(Tint=(1, .30, .07))); m = material('M_Fire'); b = B(m); b.out(b.custom('''struct S{ float h(float2 p){ return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453); } float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y); } } s;
float a=s.n(UV*7+float2(T*.05,T*.11)), c=s.n(UV*19-float2(T*.21,T*.07)), d=s.n(UV*46+T*.4), lump=s.n(UV*24+7.3)*.6+s.n(UV*55)*.4; float v=saturate(H+(a-.5)*.9+(c-.5)*.5+(d-.5)*.18-smoothstep(.42,.72,lump)*D);
float3 k=lerp(float3(.10,.004,0),float3(1,.13,.008),smoothstep(0,.5,v)); k=lerp(k,float3(1,.46,.11),smoothstep(.45,1.,v)); return k*G*(.12+2.2*v*v)*(.9+.1*s.n(float2(T*5,3)));''', F3, UV=b.e('TextureCoordinate'), T=b.e('Time'), G=b.scalar('Glow', 30), H=b.scalar('Heat', .55), D=b.scalar('Dark', .55)), 'EMISSIVE_COLOR'); b.out(b.vec('Base', (.012, .010, .009, 1)), 'BASE_COLOR', 'RGB'); b.out(b.scalar('RoughAdd', .85), 'ROUGHNESS'); b.done(used_with_nanite=True, used_with_instanced_static_meshes=True)
inst('MI_coalfire', m, dict(Glow=13)); inst('MI_embers', m, dict(Glow=7, Heat=.30, Dark=.9)); inst('MI_fire', m, dict(Glow=22, Heat=.80, Dark=.1))
exec((ROOT/'Tools/ue_materials_fx.py').read_text()) if (ROOT/'Tools/ue_materials_fx.py').exists() else None
print('MATERIALS DONE', len(EAL.list_assets('/Game/Mat')))
