import sys,time; sys.path.insert(0,'.')
from bl import *; from body import *
from scipy.sparse import coo_matrix
V,F,G,rig,L=pose()
def split(F,n):   # one quad -> four, as a matrix on vertices
    r=[];c=[];w=[];E={};k=n;O=[]
    def add(ids):
        nonlocal k
        for i in ids: r.append(k);c.append(i);w.append(1/len(ids))
        k+=1; return k-1
    for i in range(n): r.append(i);c.append(i);w.append(1.)
    for f in F:
        m=[]
        for a,b in zip(f,f[1:]+f[:1]):
            e=(min(a,b),max(a,b))
            if e not in E: E[e]=add(e)
            m.append(E[e])
        q=add(f)
        for j in range(len(f)): O.append([f[j],m[j],q,m[j-1]])
    return coo_matrix((w,(r,c)),(k,n)).tocsr(),O
tf=[F[i] for i in np.where(G=='helper-tights')[0]]; ank=rig.head[rig.idx['foot.L']][1]; wr=abs(rig.head[rig.idx['wrist.L']][0])
fc=np.array([V[f].mean(0) for f in tf]); neck=rig.head[rig.idx['neck02']][1]
keep=(fc[:,1]>ank+.02)&(fc[:,1]<neck+.02)&~((fc[:,1]>rig.head[rig.idx['neck01']][1]+.035)&(abs(fc[:,0])>.13))
tf=[f for f,k in zip(tf,keep) if k]; u=np.unique(np.concatenate(tf)); mp={int(a):i for i,a in enumerate(u)}; tf=[[mp[int(a)] for a in f] for f in tf]
S1,f1=split(tf,len(u)); S2,f2=split(f1,S1.shape[0]); S=S2@S1; print('garment',S.shape,len(f2))
# looseness: along normals in the rest pose
g=V[u].copy(); m=mesh('tmp',g,tf); N=np.array([v.normal[:] for v in m.data.vertices]); 
arm=abs(g[:,0])>.24; wx=np.clip((abs(g[:,0])-(wr-.10))/.10,0,1); leg=np.clip((.02-g[:,1])/.15,0,1)
hipz=np.exp(-((g[:,1]-rig.head[rig.idx['upperleg01.L']][1])/.12)**2); knee=np.exp(-((g[:,1]-rig.head[rig.idx['lowerleg01.L']][1])/.09)**2)*(abs(g[:,0])<.24); off=(.016+.008*arm+.012*leg+.012*hipz+.010*knee)*(1-wx)+.012*wx; g0=g+N*off[:,None]
Rk,K=[],14
rest=V.copy(); rest[u]=g0
W=rig.W
def at(t,P): return rig.skin(P,ease(L,t))
ts=np.linspace(0,1,K); ts=ts*ts*(3-2*ts)
s=reset(); s.gravity=(0,-9.8,0); bf=[F[i] for i in np.where(G=='body')[0]]
bu=np.unique(np.concatenate(bf)); bm={int(a):i for i,a in enumerate(bu)}; bf=[[bm[int(a)] for a in f] for f in bf]
STEP=4
def keyed(name,frames,faces):
    o=mesh(name,frames[0],faces); o.shape_key_add(name='b')
    for k in range(1,K):
        sk=o.shape_key_add(name=f'k{k}'); sk.data.foreach_set('co',frames[k].astype(np.float32).ravel())
        for q,v in ((k-1,0.),(k,1.),(k+1,0.)):
            if q<K: sk.value=v; sk.keyframe_insert('value',frame=1+q*STEP)
    a=o.data.shape_keys.animation_data.action
    try: fcs=a.fcurves
    except AttributeError: fcs=[c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    for c in fcs:
        for kp in c.keyframe_points: kp.interpolation='LINEAR'
    return o
BF=[at(t,V)[bu] for t in ts]; GF=[S@at(t,rest)[u] for t in ts]
body=keyed('body',BF,bf); body.modifiers.new('col','COLLISION'); body.collision.thickness_outer=.008; body.collision.thickness_inner=.02; body.collision.cloth_friction=12
# the seat
st=mesh('seat',[[-.24,-.46,.24],[.24,-.46,.24],[.24,-.46,.74],[-.24,-.46,.74],[-.24,-.405,.24],[.24,-.405,.24],[.24,-.405,.74],[-.24,-.405,.74]],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
gar=keyed('gar',GF,f2)
r0=S@g; pin=np.zeros(len(r0)); pin=np.maximum(pin,np.clip((abs(r0[:,0])-(wr-.045))/.03,0,1)); pin=np.maximum(pin,np.clip((ank+.075-r0[:,1])/.03,0,1)); nk=rig.head[rig.idx['neck01']][1]; pin=np.maximum(pin,np.clip((r0[:,1]-(nk+.02))/.03,0,1)*(abs(r0[:,0])<.12))
vg=gar.vertex_groups.new(name='pin')
for i in np.where(pin>0)[0]: vg.add([int(i)],float(pin[i]),'REPLACE')
c=gar.modifiers.new('cloth','CLOTH'); q=c.settings; q.quality=9; q.mass=.22; q.tension_stiffness=q.compression_stiffness=12; q.shear_stiffness=6; q.bending_stiffness=.35; q.tension_damping=q.compression_damping=6; q.air_damping=2; q.vertex_group_mass='pin'; q.pin_stiffness=1; q.shrink_min=q.shrink_max=-.09
c.collision_settings.collision_quality=5; c.collision_settings.distance_min=.003; c.collision_settings.use_self_collision=False
END=1+(K-1)*STEP+14; c.point_cache.frame_start=1; c.point_cache.frame_end=END; s.frame_end=END
t0=time.time()
for f in range(1,END+1):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); e=gar.evaluated_get(dg)
    if f%10==0 or f==END: print(f,round(time.time()-t0,1),flush=True)
co=np.empty(len(r0)*3,np.float32); e.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); print('nan',np.isnan(co).any(),co.min(0),co.max(0))
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([Vector(p) for p in BF[-1]],bf); mv=np.zeros(len(co))
for it in range(3):
    for i,p in enumerate(co):
        q_,n_,_i,d_=bv.find_nearest(Vector(p)); sd=(Vector(p)-q_).dot(n_)
        if sd<.006 and pin[i]<.5: co[i]=np.array(q_+n_*.0085); mv[i]=1
    A=np.array(f2); e_=np.r_[A[:,[0,1]],A[:,[1,2]],A[:,[2,3]],A[:,[3,0]]]; n=len(co); M=coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(n,n)).tocsr(); dg_=np.asarray(M.sum(1)).ravel()
    w_=mv.copy()
    for _ in range(3): w_=np.maximum(w_,(M@w_)/dg_*1.0)
    w_=np.clip(w_,0,1)*(pin<.5)
    for _ in range(4): co=co+(w_*.6)[:,None]*((M@co)/dg_[:,None]-co)
print('pushed out',int(mv.sum())); np.savez('cloth.npz',P=co,F=np.array(f2),R=r0,pin=pin,B=BF[-1],BF=np.array([f if len(f)==4 else f+[f[0]] for f in bf]),bu=bu,LBS=GF[-1])
