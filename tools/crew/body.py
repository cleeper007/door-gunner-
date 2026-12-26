# posed gunner. "Gunner space": x to his left... feet on y=-.82, facing +z; game huey space = (-x-.62, y, -z)
from mh import *
from scipy.spatial.transform import Rotation as Ro
SK={'macrodetails/caucasian-male-young':1.0,'macrodetails/universal-male-young-averagemuscle-averageweight':1.0}
def toG(P,off=0): return np.c_[-(P[:,0]),P[:,1],1.59-P[:,2]]        # gun space -> gunner space
def huG(P): return np.c_[-(P[:,0]+.62),P[:,1],-P[:,2]]               # huey space -> gunner space
import json
_s=json.load(open('scene.json')); ARMS=np.array(_s['arms']['p']).reshape(-1,3)
def sect(sd,z): 
    a=ARMS[(ARMS[:,0]*sd>0)&(abs(ARMS[:,2]-z)<.015)]; return toG(a[None].mean(1))[0]
def pose():
    V,F,G=man(SK); V=V*(1.79/(V[:,1].max()-V[V[:,1]<0][:,1].min())) if False else V
    b=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]])); h=V[b,1].max()-V[b,1].min(); V=V*(1.79/h); rig=Rig(V)
    hd=.5*(rig.head[rig.idx['head']]+rig.tail[rig.idx['head']])
    L={}; hip=np.array([0,-.40+.115,.535]); L['root_move']=hip-.5*(rig.head[rig.idx['upperleg01.L']]+rig.head[rig.idx['upperleg01.R']])
    X=[1,0,0]; Y=[0,1,0]
    # slouch forward over the gun, head up
    L['root']=rot(X,-.10); 
    for n,a in (('spine05',.17),('spine04',.13),('spine03',.08),('spine02',.07),('spine01',.05),('neck01',-.03),('neck02',-.02),('head',-.16)): L[n]=rot(X,a)
    for s,sd in (('L',1),('R',-1)):
        L['upperleg01.'+s]=np.eye(3); foot=np.array([sd*.185,-.82+.105,.93 if sd>0 else .84])
        limb(rig,L,['upperleg01.'+s,'upperleg02.'+s],['lowerleg01.'+s,'lowerleg02.'+s],'foot.'+s,foot,np.array([sd*.25,.75,.6]))
        R,T=rig.fk(L); P=R[rig.par[rig.idx['foot.'+s]]]; L['foot.'+s]=P.T@rot(Y,sd*.18)
        L['clavicle.'+s]=rot(Y,-sd*.16)@rot([0,0,1],-sd*.04)
        w=sect(-sd,.425); e=sect(-sd,.70); 
        limb(rig,L,['upperarm01.'+s,'upperarm02.'+s],['lowerarm01.'+s,'lowerarm02.'+s],'wrist.'+s,w,np.array([sd*.55,-1,-.1]))
        # hand follows the glove
        R,T=rig.fk(L); P=R[rig.par[rig.idx['wrist.'+s]]]; g=sect(-sd,.36)-w; rest=rig.tail[rig.idx['wrist.'+s]]-rig.head[rig.idx['wrist.'+s]]; L['wrist.'+s]=arc(rest,P.T@g)
        R,T=rig.fk(L); print(s,'wrist want',w.round(3),'got',T[rig.idx['wrist.'+s]].round(3),'elbow',T[rig.idx['lowerarm01.'+s]].round(3),'sculpt elbow',e.round(3),'shoulder',T[rig.idx['upperarm01.'+s]].round(3))
    R,T=rig.fk(L); i=rig.idx['head']; print('head c',(T[i]+R[i]@(hd-rig.head[i])).round(3))
    return V,F,G,rig,L
def ease(L,t):
    o={}
    for k,v in L.items(): o[k]=v*t if k=='root_move' else frac(v,t)
    return o
