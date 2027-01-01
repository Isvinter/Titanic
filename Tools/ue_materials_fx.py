# Sea, room water and sky. Executed by ue_materials.py (shares its helpers).
EAL = unreal.EditorAssetLibrary; RP, SW_, FO, ST_, HM, SM_ = [EAL.load_asset('/Game/Tex/T_'+n) for n in ('ripple_n', 'swell_n', 'foam', 'milkyway', 'hullmask', 'starmap')]
for t in (RP, SW_, ST_, SM_): t.set_editor_property('address_x', X.TextureAddress.TA_WRAP); t.set_editor_property('address_y', X.TextureAddress.TA_WRAP)
INSIDE = '''
struct S { static float half_(Texture2D T, SamplerState s, float x, float z){ float2 q=float2((x+140)/280*1023, z/32*255); float2 i=floor(q), f=q-i; float v[4]; for(int k=0;k<4;k++){ float2 c=T.SampleLevel(s,(i+float2(k&1,k>>1)+.5)/float2(1024,256),0).rg; v[k]=(c.r*255*256+c.g*255)/65535*16; } return lerp(lerp(v[0],v[1],f.x),lerp(v[2],v[3],f.x),f.y); }
 static float in_(Texture2D T, SamplerState s, float3 p, float side){ if((p.x+5)*side<0) return 0; float sh=p.x>10?3.96*pow(max(0,(p.x-10)/119.5),2):1.52*pow(max(0,(-p.x-30)/99.5),2); float top=p.x>90.83||p.x<-106.38?22.479:p.x>75.29?19.736:p.x>72.24?22.479:p.x>-67.06?25.222:p.x>-94.49?22.479:19.736; if(p.z>top+sh-.01||p.z<0) return 0; return abs(p.y)<half_(T,s,p.x,p.z)-.06 ? 1 : 0; } };'''
def slw(b, scat, absb, g=.0):
    o = b.e('SingleLayerWaterMaterialOutput')
    for n, pin in ((scat, 'ScatteringCoefficients'), (absb, 'AbsorptionCoefficients')):
        if not MEL.connect_material_expressions(n, 'RGB', o, pin): X.log_error('slw pin '+pin)
def water(name, mask):
    m = material(name); b = B(m); t = b.e('Time')
    if mask: p = b.e('LocalPosition') if hasattr(X, 'MaterialExpressionLocalPosition') else b.e('PreSkinnedPosition'); uv = b.custom('return P.xy/100+float2(R,0);', F2, P=p, R=b.scalar('Run', 0))
    else: uv = b.e('TextureCoordinate')
    amp = b.scalar('Amp', .13)
    n = b.custom("""struct W { static float2 l(Texture2D T, SamplerState s, float2 u, float a, float z, float2 v){ float c=cos(a), q=sin(a); float2x2 M=float2x2(c,-q,q,c); return mul(Texture2DSample(T,s,mul(M,u)/z+v).xy*2-1, M); } };
float2 a=W::l(N1,N1Sampler,UV,.31,4.1,T*float2(.012,.007)), c=W::l(N1,N1Sampler,UV,1.93,5.7,T*float2(-.009,.011)), e=W::l(N1,N1Sampler,UV,4.4,17.3,T*float2(.004,-.003));
float2 d=W::l(N2,N2Sampler,UV,.52,61.,T*float2(.0021,.0013)), f=W::l(N2,N2Sampler,UV,2.27,143.,T*float2(-.0008,.0011)); float2 q=W::l(N2,N2Sampler,UV,1.1,911.,0)+W::l(N2,N2Sampler,UV,3.7,607.,0);
float g=lerp(1,saturate(.62+1.1*(q.x+q.y)),Far); float2 k=((a+c)*g+e*.7*Far)*Amp+(d+f*Far)*Sw*lerp(1,.62,Far); return normalize(float3(k,1));""", F3, N1=b.texo(RP), N2=b.texo(SW_), UV=uv, T=t, Amp=amp, Sw=b.scalar('Swell', .22 if mask else .06), Far=b.scalar('Far', 1 if mask else 0)); b.out(n, 'NORMAL')
    b.out(b.vec('Base', (.0, .0, .0, 1)), 'BASE_COLOR', 'RGB'); b.out(b.custom('return R+K*saturate(D/60000.);', F1, R=b.scalar('Roughness', .03), K=b.scalar('FarRough', .13 if mask else 0), D=b.e('PixelDepth')), 'ROUGHNESS'); b.out(b.scalar('Specular', .255), 'SPECULAR'); b.out(b.scalar('Metal', 0), 'METALLIC'); b.out(b.scalar('Opacity', 0), 'OPACITY')   # 0: clear water; the default 1 is an opaque skin over it
    slw(b, b.vec('Scatter', (.0006, .0016, .0018, 0) if mask else (.0016, .0026, .0024, 0)), b.vec('Absorb', (.010, .0035, .0030, 0) if mask else (.0045, .0020, .0019, 0)))
    if mask:
        wp = b.e('TruncateLWC'); MEL.connect_material_expressions(b.e('WorldPosition'), '', wp, '')
        o = [(b.vec(f'Other{i}', tuple(1. if j == i else 0. for j in range(3))+(0.,)), 'RGBA') for i in range(3)]
        b.out(b.custom(INSIDE+'\nfloat side=Ref; float m=Broken>.5?S::in_(T,TSampler,P/100,side):max(S::in_(T,TSampler,P/100,1),S::in_(T,TSampler,P/100,-1)); if(Broken>.5){ float3 q=float3(dot(O0,float4(P,1)),dot(O1,float4(P,1)),dot(O2,float4(P,1))); m=max(m,S::in_(T,TSampler,q/100,-side)); } return 1-m;', F1, T=b.texo(HM), P=wp, Ref=b.scalar('Ref', 1), Broken=b.scalar('Broken', 0), O0=o[0], O1=o[1], O2=o[2]), 'OPACITY_MASK'); b.vec('Origin', (0, 0, 0, 0))
        ax = [(b.vec('Star'+k, v), 'RGB') for k, v in zip('XYZU', ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 1, 0)))]      # axes of the firmament and the zenith, from TitanicSea
        b.out(b.custom("""float c0=dot(V,U); if(c0<=0) return 0; float3 n=normalize(lerp(U,N,Calm)), r=reflect(-V,n); float h=dot(r,U); if(h<=0) return 0;
float air=1/(h+.03*exp(-11*h)), ext=pow(10,-.022*(air-1))*smoothstep(0,.02,h);
float3 o=P/100, lo=float3(-138,-14.2,-400), hi=float3(130.5,14.2,Broken>.5?-400:30.5), a=(lo-o)/r, b=(hi-o)/r, mn=min(a,b), mx=max(a,b); float t0=max(mn.x,max(mn.y,mn.z)), t1=min(mx.x,min(mx.y,mx.z)); float ship=t1>max(t0,0)?smoothstep(0,4,t1-max(t0,0)):0;
float3 d=float3(dot(r,X),dot(r,Y),dot(r,Z)); float s=M.SampleLevel(MSampler,float2(atan2(-d.y,d.x)/6.2831853,.5-asin(clamp(d.z,-1,1))/3.14159265),Mip).r;
float f=.02+.98*pow(1-saturate(dot(V,n)),5); return s*s*4*f*ext*(1-ship)*Stars*float3(.90,.95,1);""", F3, V=b.e('CameraVectorWS'), N=b.e('PixelNormalWS'), U=ax[3], X=ax[0], Y=ax[1], Z=ax[2], P=wp, M=b.texo(SM_), Broken=b.scalar('Broken', 0), Calm=b.scalar('Calm', .16), Mip=b.scalar('StarMip', 0.), Stars=b.scalar('Stars', .85)), 'EMISSIVE_COLOR')      # each star has its image in the flat sea
    b.done(blend_mode=X.BlendMode.BLEND_MASKED if mask else X.BlendMode.BLEND_OPAQUE, two_sided=True, shading_model=X.MaterialShadingModel.MSM_SINGLE_LAYER_WATER, used_with_nanite=not mask, used_with_instanced_static_meshes=not mask); return m
MS = water('M_Sea', True); MR = water('M_RoomWater', False); inst('MI_sea', MS); inst('MI_room_water', MR, dict(Amp=.22), dict(Scatter=(.0005, .0009, .0008, 0), Absorb=(.0016, .0007, .0007, 0))); inst('MI_pool_water', MR, dict(Amp=.10), dict(Scatter=(.0001, .0003, .0003, 0), Absorb=(.0012, .0002, .00015, 0)))
m = material('M_Sky'); b = B(m); m.set_editor_property('shading_model', X.MaterialShadingModel.MSM_UNLIT); lp = b.e('LocalPosition') if hasattr(X, 'MaterialExpressionLocalPosition') else b.e('PreSkinnedPosition')
b.out(b.custom('float3 d=normalize(P); float h=saturate(d.z); float3 g=lerp(float3(.016,.020,.026),float3(.0045,.0060,.0095),pow(h,.35)); return g*Gain;', F3, P=lp, Gain=b.scalar('Gain', .36)), 'EMISSIVE_COLOR'); b.done(two_sided=True, is_sky=True); inst('MI_sky', m)
# stars and Milky Way (gen_stars.py): additive, turned with the hour; Up is the zenith in the axes of the mesh, set by TitanicSea
AIR = 'float h=dot(normalize(P),normalize(Up)); float air=1/(max(h,0)+.03*exp(-11*max(h,0))); float ext=pow(10,-.022*(air-1))*smoothstep(-.003,.004,h);'
def heavens(name, code, **k):
    m = material(name); b = B(m); m.set_editor_property('shading_model', X.MaterialShadingModel.MSM_UNLIT); lp = b.e('LocalPosition') if hasattr(X, 'MaterialExpressionLocalPosition') else b.e('PreSkinnedPosition')
    up = b.e('VectorParameter', parameter_name='Up', default_value=X.LinearColor(0, 0, 1, 0), use_custom_primitive_data=True, primitive_data_index=0); q = {a: b.scalar(a, v) if isinstance(v, float) else b.texo(v) for a, v in k.items()}
    b.out(b.custom(AIR+code, F3, P=lp, Up=(up, 'RGB'), UV=b.e('TextureCoordinate'), T=b.e('Time'), **q), 'EMISSIVE_COLOR'); b.done(blend_mode=X.BlendMode.BLEND_ADDITIVE, two_sided=True); return m
inst('MI_stars', heavens('M_Stars', """float2 w=floor(UV/2+1e-4), p=(UV-2*w)*2-1; float mag=w.x/6-2.5, bv=w.y/6-.3, r=dot(p,p); float3 c=bv<.35?lerp(float3(.66,.79,1),float3(1,.98,.96),saturate((bv+.3)/.65)):lerp(float3(1,.98,.96),float3(1,.66,.36),saturate((bv-.35)/1.3));
float id=dot(floor(normalize(P)*400),float3(1.7,3.1,5.3)); float tw=1+.42*saturate(air/5)*sin(T*9.1+id)*sin(T*5.3+id*1.7)+.12*sin(T*13.7+id*2.3)*saturate(air/2); return c*pow(10,-.4*(mag-1)*Flat)*exp(-5.2*r)*saturate(1.15-r)*ext*tw*Gain;""", Gain=1.1, Flat=.62))
inst('MI_milkyway', heavens('M_MilkyWay', 'float v=Texture2DSampleLevel(M,MSampler,UV,0).r; return v*v*float3(.86,.93,1)*ext*Gain;', M=ST_, Gain=.0065))
