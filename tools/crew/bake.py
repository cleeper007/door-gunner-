# low meshes, one atlas for the head and one for the body, everything baked from the sculpts
import sys,time; sys.path.insert(0,'.')
from bl import *; import random
from mathutils.bvhtree import BVHTree
RES=int(sys.argv[1]) if len(sys.argv)>1 else 1024
s=reset(); H=dict(np.load('high.npz').items()); H.update(np.load('gear.npz').items()); cl=np.load('cloth.npz')
GROUP={'head':['helmet','visor','boom','mic','chin','face'],'body':['suit','vest','bootL','bootR']}
TRIS=dict(helmet=4200,visor=360,boom=170,mic=130,chin=260,face=3000,suit=8200,vest=3400,bootL=800,bootR=800,cord=260); DENS=dict(helmet=1.,visor=.55,boom=.8,mic=1.,chin=.8,face=1.35,suit=1.,vest=1.15,bootL=.75,bootR=.75,cord=.7)
def himat(n):
    m=bpy.data.materials.new('h_'+n); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); L.new(e.outputs[0],o.inputs[0]); v=N.new('ShaderNodeVertexColor'); v.layer_name='col'; co=N.new('ShaderNodeTexCoord')
    def noise(sc,det=4,st=(1,1,1),rot=(0,0,0)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; mp.inputs['Rotation'].default_value=rot; L.new(co.outputs['Object'],mp.inputs[0]); k=N.new('ShaderNodeTexNoise'); k.inputs['Scale'].default_value=sc; k.inputs['Detail'].default_value=det; L.new(mp.outputs[0],k.inputs['Vector']); return k.outputs[0]
    def ramp(x,a,b,c0=0,c1=1): r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b; r.inputs[3].default_value=c0; r.inputs[4].default_value=c1; L.new(x,r.inputs[0]); return r.outputs[0]
    def mix(f,a,b,mode='MIX'):
        k=N.new('ShaderNodeMix'); k.data_type='RGBA'; k.blend_type=mode
        for i,x in ((0,f),(6,a),(7,b)):
            if isinstance(x,(int,float)): k.inputs[i].default_value=x if i==0 else (x,x,x,1)
            elif isinstance(x,tuple): k.inputs[i].default_value=(*x,1)
            else: L.new(x,k.inputs[i])
        return k.outputs[2]
    c=v.outputs[0]; q=v.outputs[1]
    if n=='helmet':
        g=N.new('ShaderNodeNewGeometry'); edge=ramp(g.outputs['Pointiness'],.515,.56); w=ramp(noise(26,6),.35,.65,.82,1.14); c=mix(1.,c,w,'MULTIPLY')
        chip=ramp(noise(120,5),.665,.685); wear=N.new('ShaderNodeMath'); wear.operation='MULTIPLY'; L.new(edge,wear.inputs[0]); L.new(ramp(noise(70,5),.45,.6),wear.inputs[1])
        s1=ramp(noise(55,2,(14,1,1),(.4,.3,.9)),.705,.73); s2=ramp(noise(60,2,(1,16,1.3),(.9,.2,.3)),.71,.735)
        for f,col in ((ramp(chip,0,1,0,.75),(.15,.14,.085)),(ramp(wear.outputs[0],0,1,0,.55),(.14,.13,.085)),(ramp(s1,0,1,0,.55),(.125,.125,.082)),(ramp(s2,0,1,0,.6),(.032,.032,.021))): c=mix(f,c,col)
        c=mix(ramp(noise(9,5),.42,.72,0,.30),c,(.10,.074,.048)); q=mix(ramp(noise(30,6),.35,.7,0,.42),q,.78)
    elif n in('suit','vest','face'): c=mix(1.,c,ramp(noise(520 if n!='face' else 900,3),.3,.7,.90,1.10),'MULTIPLY'); c=mix(1.,c,ramp(noise(14,5),.3,.7,.88,1.10) if n!='face' else 1.0,'MULTIPLY')
    elif n!='visor': c=mix(ramp(noise(30,5),.45,.7,0,.25),c,(.07,.05,.034))
    e2=N.new('ShaderNodeEmission'); L.new(q,e2.inputs[0]); L.new(c,e.inputs[0]); m['c']=e.name; m['q']=e2.name; m['o']=o.name; return m
def setpass(k):
    for m in bpy.data.materials:
        if m.name.startswith('h_'): t=m.node_tree; t.links.new(t.nodes[m[k]].outputs[0],t.nodes[m['o']].inputs[0])
def highobj(n):
    o=mesh('H_'+n,H[n+'_P'],H[n+'_F'],himat(n)); a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[H[n+'_C'],H[n+'_Q']].astype(np.float32).ravel()); return o
hi={n:highobj(n) for g in GROUP.values() for n in g}
# hands and gun only cast occlusion
P,I=game('arms'); from body import toG
# ---- low meshes
def low(n):
    if n=='suit': o=mesh('L_'+n,cl['P'],cl['F'])
    elif n=='face': o=mesh('L_'+n,H['face_P'],H['face_F'])
    else: o=mesh('L_'+n,H[n+'_P'],H[n+'_F'])
    bpy.context.view_layer.objects.active=o; tri=sum(len(p.vertices)-2 for p in o.data.polygons)
    if n=='suit':   # follow the pockets and big creases too
        bv=BVHTree.FromPolygons([Vector(p) for p in H['suit_P'][::1]],[tuple(f) for f in H['suit_F'].tolist()])
        for v in o.data.vertices: q=bv.find_nearest(v.co); v.co=q[0]
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,TRIS[n]/tri*(1.55 if n in('helmet','face','suit') else 1.1)); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); return o
lo={}
for g in GROUP.values():
    for n in g: lo[n]=low(n); print(n,len(lo[n].data.polygons),flush=True)
# throw away what nobody can ever see
allv=[];allf=[];k=0
for n in lo:
    m=lo[n].data; allv+=[v.co.copy() for v in m.vertices]; allf+=[tuple(i+k for i in p.vertices) for p in m.polygons]; k=len(allv)
bv=BVHTree.FromPolygons(allv,allf); random.seed(1)
import bmesh
for n in lo:
    if n in('visor','boom','mic'): continue
    b=bmesh.new(); b.from_mesh(lo[n].data); dead=[]
    for f in b.faces:
        c=f.calc_center_median(); hit=0
        for q in range(300 if n in GROUP['head'] else 140):
            d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); d=(d+f.normal*1.05).normalized()
            pts=(c,f.verts[0].co.lerp(c,.2),f.verts[1].co.lerp(c,.2),f.verts[2].co.lerp(c,.2)); h=bv.ray_cast(pts[q%4]+f.normal*.0012,d,.9)
            if h[0] is None: break
        else: dead.append(f)
    dead=set(dead)
    for _ in range(3 if n in('suit','face','vest') else 2): dead={f for f in dead if not any(g not in dead for e in f.edges for g in e.link_faces)}
    bmesh.ops.delete(b,geom=list(dead),context='FACES'); b.to_mesh(lo[n].data); b.free(); print('kept',n,len(lo[n].data.polygons))
for n,o in lo.items(): o['part']=n; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
P,I=game('gun'); mesh('X_gun',toG(P),I); P,I=game('arms'); mesh('X_arms',toG(P),I[(P[I][:,:,2]<.42).all(1)])
def sel(l,act=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active=act or l[0]
# the suit is cut like a pattern (front and back of body, sleeves, legs) and the face opens at the nape
from body import *
with __import__('contextlib').redirect_stdout(__import__('io').StringIO()): V_,F_,G_,rig,Lp=pose()
from scipy.spatial import cKDTree
kc=cKDTree(cl['P']); J=lambda n:rig.head[rig.idx[n]]
def unwrap(o,n):
    b=bmesh.from_edit_mesh(o.data); b.faces.ensure_lookup_table(); ce=np.array([f.calc_center_median()[:] for f in b.faces])
    if n=='suit':
        d_,j=kc.query(ce,k=6); r=cl['R'][j].mean(1); sx=np.where(r[:,0]>=0,1.,-1.); q=r*np.c_[sx,np.ones((len(r),2))]; hy=J('upperleg01.L')[1]; arm=(q[:,0]>.185)&(q[:,1]>hy+.12); leg=(q[:,1]<hy-.05)&~arm
        def side(a,m,c):
            lo_=((q-m)@(m-a)>0)[:,None]; u1=(m-a)/np.linalg.norm(m-a); u2=(c-m)/np.linalg.norm(c-m); ax=np.where(lo_,m+((q-m)@u2)[:,None]*u2,a+((q-a)@u1)[:,None]*u1); return (q-ax)[:,2]>0
        fr=np.where(arm,side(J('upperarm01.L'),J('lowerarm01.L'),J('wrist.L')),np.where(leg,side(J('upperleg01.L'),J('lowerleg01.L'),J('foot.L')),r[:,2]>.5*(J('spine01')[2]+J('spine03')[2])+.01)); lab=np.where(arm,1,np.where(leg,2,0))*4+fr*2+(sx>0)*(arm|leg)
        # smooth the borders so a chart does not end in single stray triangles
        for _ in range(12):
            nl=lab.copy()
            for f in b.faces:
                nb=[lab[g.index] for e in f.edges for g in e.link_faces if g is not f]
                if len(nb)>=2 and max(nb.count(x) for x in nb)>=2:
                    m=max(set(nb),key=nb.count)
                    if nb.count(m)>=2: nl[f.index]=m
            lab=nl
        for e in b.edges: e.seam=bool(len(e.link_faces)<2 or lab[e.link_faces[0].index]!=lab[e.link_faces[1].index])
    else:
        zc=np.median(ce[:,2])
        for e in b.edges: x=[f.calc_center_median() for f in e.link_faces]; e.seam=bool(len(x)==2 and x[0].x*x[1].x<=0 and .5*(x[0].z+x[1].z)<zc)
    bmesh.update_edit_mesh(o.data); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=40,fill_holes=True,margin=0)
out={}
ONLY=sys.argv[2]
for g,parts in [(ONLY,GROUP[ONLY])]:
    for n in parts:
        o=lo[n]; sel([o]); o.data.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); unwrap(o,n) if n in('suit','face') else bpy.ops.uv.smart_project(angle_limit=math.radians(72 if n in('suit','helmet','face') else 66),island_margin=0,scale_to_bounds=False,correct_aspect=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        m=o.data; nl=len(m.loops); uv=np.empty(nl*2,np.float32); m.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); ar=0;a3=0
        for p in m.polygons: a,b_,c=[uv[i] for i in p.loop_indices[:3]]; ar+=abs((b_-a)[0]*(c-a)[1]-(b_-a)[1]*(c-a)[0])/2; a3+=p.area
        uv*=math.sqrt(a3/ar)*DENS[n]*2; m.uv_layers[0].data.foreach_set('uv',uv.ravel())
    L=[lo[n] for n in parts]; sel(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0042); bpy.ops.object.mode_set(mode='OBJECT')
    s.cycles.use_denoising=False; bk=s.render.bake; bk.use_selected_to_active=True; bk.margin=max(8,RES//110); bk.use_clear=False
    img={k:bpy.data.images.new(g+k,RES,RES,float_buffer=True,is_data=True) for k in('c','q','n','a')}; img['n'].generated_color=(.5,.5,1,1); img['a'].generated_color=(1,1,1,1)
    for n in parts:
        o=lo[n]; m=bpy.data.materials.new('l_'+n); m.use_nodes=True; t=m.node_tree; im=t.nodes.new('ShaderNodeTexImage'); t.nodes.active=im; o.data.materials.clear(); o.data.materials.append(m)
        ext=.014 if n in('suit','vest') else .006; bk.cage_extrusion=ext; bk.max_ray_distance=ext*2.6
        for x in bpy.data.objects:   # only the matching sculpt receives rays; everything shades occlusion
            if x.name[:2]=='L_': x.hide_render=x is not o
        for k,ty,sm in (('c','EMIT',4),('q','EMIT',2),('n','NORMAL',6),('a','AO',48)):
            im.image=img[k]; s.cycles.samples=sm if RES<2000 or k=='a' and sm<24 else max(1,sm//2)
            for x in bpy.data.objects:
                if x.name[:2]=='H_': x.hide_render=(k!='a' and x.name!='H_'+n)
                if x.name[:2]=='X_': x.hide_render=k!='a'
            if k in 'cq': setpass(k)
            sel([hi[n],o],o); bpy.ops.object.bake(type=ty)
    for k in img:
        a=np.empty(RES*RES*4,np.float32); img[k].pixels.foreach_get(a); np.save(f'bk_{g}_{k}.npy',a.reshape(RES,RES,4)[::-1,:,:3])
    P=[];U=[];N_=[];Fa=[];b=0;pi=[]
    for n in parts:
        m=lo[n].data; nl=len(m.loops); uv=np.empty(nl*2,np.float32); m.uv_layers[0].data.foreach_get('uv',uv); vi=np.empty(nl,np.int32); m.loops.foreach_get('vertex_index',vi); co=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',co); cn=np.array([c.vector[:] for c in m.corner_normals],np.float32)
        key=np.c_[vi,np.round(uv.reshape(-1,2)*65535)].astype(np.int64); u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); P.append(co.reshape(-1,3)[vi[ix]]); U.append(uv.reshape(-1,2)[ix]); N_.append(cn[ix]); f=inv.reshape(-1,3)+b; Fa.append(f); pi.append((n,len(f))); b+=len(ix)
    out.update({g+'_P':np.concatenate(P),g+'_U':np.concatenate(U),g+'_N':np.concatenate(N_),g+'_F':np.concatenate(Fa)}); print(g,'verts',b,'tris',pi,flush=True)
np.savez(f'low_{ONLY}.npz',**out)
