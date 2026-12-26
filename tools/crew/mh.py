# MakeHuman base mesh (CC0): shape targets, skeleton, skin weights and a small numpy poser
import json, numpy as np
D='mh/makehuman/data/'
def load_obj():
    V=[];F=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.append([int(t.split('/')[0])-1 for t in l.split()[1:]]); G.append(g)
    return np.array(V),F,np.array(G)
def target(V,name,w):
    for l in open(D+'targets/'+name+'.target'):
        if l[0]!='#' and l.strip():
            i,x,y,z=l.split(); V[int(i)]+=w*np.array([float(x),float(y),float(z)])
def man(T):
    V,F,G=load_obj()
    for n,w in T.items(): target(V,n,w)
    return V*.1,F,G   # metres
class Rig:
    def __init__(s,V):
        k=json.load(open(D+'rigs/default.mhskel')); s.b=k['bones']; j={n:V[i].mean(0) for n,i in k['joints'].items()}
        s.names=[]; 
        def add(n):
            if n in s.names: return
            p=s.b[n]['parent']
            if p: add(p)
            s.names.append(n)
        for n in s.b: add(n)
        s.idx={n:i for i,n in enumerate(s.names)}; s.par=[s.idx[s.b[n]['parent']] if s.b[n]['parent'] else -1 for n in s.names]
        s.head=np.array([j[s.b[n]['head']] for n in s.names]); s.tail=np.array([j[s.b[n]['tail']] for n in s.names])
        w=json.load(open(D+'rigs/default_weights.mhw'))['weights']; W=np.zeros((len(V),len(s.names)),np.float32)
        for n,l in w.items():
            for i,x in l: W[i,s.idx[n]]+=x
        t=W.sum(1); s.unw=t<1e-6; W[~s.unw]/=t[~s.unw][:,None]; W[s.unw,0]=1; s.W=W; s.L={}  # local rotation per bone (matrices in rest axes)
    def fk(s,L):
        n=len(s.names); R=[None]*n; T=np.zeros((n,3))
        for i in range(n):
            p=s.par[i]; r=L.get(s.names[i],np.eye(3))
            if p<0: R[i]=r; T[i]=s.head[i]+L.get('root_move',0)
            else: R[i]=R[p]@r; T[i]=T[p]+R[p]@(s.head[i]-s.head[p])
        return np.array(R),T
    def skin(s,V,L):
        R,T=s.fk(L); X=np.einsum('bij,vj->vbi',R,V)-np.einsum('bij,bj->bi',R,s.head)[None]+T[None]; return np.einsum('vb,vbi->vi',s.W,X)
def rot(ax,a):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def arc(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c)
    return np.eye(3) if s<1e-8 else rot(c,np.arctan2(s,a@b))
def frac(R,t):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-6: return np.eye(3)
    return rot([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]],a*t)
def limb(rig,L,up,lo,end,target,pole):
    """aim a chain (lists of bones) at target, joint pushed to pole; all in rest axes"""
    R,T=rig.fk(L); i,j,k=rig.idx[up[0]],rig.idx[lo[0]],rig.idx[end]; o=T[i]; l1=np.linalg.norm(rig.head[j]-rig.head[i]); l2=np.linalg.norm(rig.head[k]-rig.head[j])
    d=target-o; D=min(np.linalg.norm(d),(l1+l2)*.998); d/=np.linalg.norm(d); ca=(l1*l1+D*D-l2*l2)/(2*l1*D); sa=np.sqrt(max(0,1-ca*ca)); e=pole-(pole@d)*d; e/=np.linalg.norm(e); m=o+d*l1*ca+e*l1*sa
    P=R[rig.par[i]]; L[up[0]]=arc(rig.head[j]-rig.head[i],P.T@(m-o)); R,T=rig.fk(L); P=R[rig.par[j]]; L[lo[0]]=arc(rig.head[k]-rig.head[j],P.T@(o+d*D-T[j])); return L
