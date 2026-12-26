# sculpted kit, as distance fields turned into meshes: helmet, visor, armour vest, boots, cords
import sys,time; sys.path.insert(0,'.')
from body import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
V,F,G,rig,L=pose(); R,T=rig.fk(L); hi=rig.idx['head']; h0=rig.head[hi]
d=np.load('cloth.npz'); out={}
sm=lambda a,b,k:(lambda h: b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))     # smooth union
smx=lambda a,b,k:-sm(-a,-b,k)
ell=lambda p,c,r:(lambda k:(np.linalg.norm(k,axis=-1)-1)*min(r))((p-np.array(c))/np.array(r))
def grid(lo,hi_,h):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi_)]; return np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
def iso(D,lo,h,name,col=None,rough=None,xf=None):
    P,Fa,_,_=marching_cubes(D,0,spacing=(h,)*3); P=P+np.array(lo); Fa=Fa[:,::-1]
    # orient outward
    a,b,c=P[Fa[:,0]],P[Fa[:,1]],P[Fa[:,2]]
    if (np.einsum('ij,ij->i',a,np.cross(b,c)).sum())<0: Fa=Fa[:,::-1]
    C,Q=(col(P) if callable(col) else (np.tile(col,(len(P),1)),np.full(len(P),rough))); X=xf(P) if xf else P
    out[name]=dict(P=X.astype(np.float32),F=Fa.astype(np.int32),C=C.astype(np.float32),Q=Q.astype(np.float32),R=P.astype(np.float32)); print(name,len(P),len(Fa),flush=True)
hxf=lambda P:(P-h0)@R[hi].T+T[hi]
# ---- head measurements (rest space)
bi=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]])); HB=V[bi]; hb=HB[HB[:,1]>h0[1]+.0]; ey=V[np.unique(np.concatenate([F[i] for i in np.where(G=='helper-l-eye')[0]]))].mean(0)
top=HB[:,1].max(); cz=.5*(hb[:,2].min()+hb[:,2].max()); print('head top',top,'eye',ey,'z',hb[:,2].min(),hb[:,2].max(),'halfw',abs(hb[:,0]).max(),'chin',)
O=np.array([0,ey[1],cz-.008]); print('origin',O)
np.savez('head.npz',O=O,R=R[hi],T=T[hi],h0=h0)
def helmet():
    h=.0016; lo=np.array([-.150,-.150,-.185]); g=grid(lo,[.150,.165,.185],h); x,y,z=g[...,0],g[...,1],g[...,2]; ax=np.abs(x); s=np.stack([ax,y,z],-1)
    def shell(o):
        a=ell(g,(0,.018,-.006),(.124+o,.128+o,.150+o)); side=ell(s,(.060,-.040,-.022),(.062+o,.092+o,.098+o)); nape=ell(g,(0,-.030,-.070),(.086+o,.082+o,.078+o)); r=sm(sm(a,side,.045),nape,.04)
        cup=ell(s,(.098,-.038,-.012),(.036+o,.056+o,.050+o)); return sm(r,cup,.016)
    S=shell(0); I=shell(-.013)
    # what the face opening and the bottom edge cut away
    brow=.046+.25*ax*ax/.1; edge=.050-.30*np.clip(-(y+.02),0,.1)        # opening's rear edge in z, sweeping back below the ear
    face=smx(-(z-edge),(y-brow),.030)                                     # inside the opening when both negative
    bot=(y+.098+.22*np.clip(z+.02,-.06,.09)-.10*np.clip(ax-.06,0,.06)); cut=sm(face,bot,.022)
    wall=np.maximum(S,-I); D=smx(wall,-cut,.004)
    mid=S+.0065; trim=np.sqrt(mid**2+cut**2)-.0068; D=sm(D,trim,.002)
    # visor cover on the forehead, its slot and the locking knob
    H=shell(.0075); yy=y-.018; ang=np.arctan2(np.maximum(yy,1e-4),z+.006); hw=.078+.012*np.sin(np.clip(ang,0,1.5)); reg=np.maximum(np.maximum(ax-hw,brow+.004-y),ang-1.52); hous=smx(H,reg,.010); hous=np.maximum(hous,-(S+.004))
    slot=np.maximum(np.maximum(ax-.0055,-(H+.0035)),np.maximum(ang-1.36,.42-ang)); hous=smx(hous,-slot,.002); D2=sm(D,hous,.003)
    kc=np.array([0,.018+.128*np.sin(.62)+.010,-.006+.150*np.cos(.62)+.006]); kn=np.array([0,np.sin(.72),np.cos(.72)]); q=g-kc; al=q@kn; ra=np.linalg.norm(q-al[...,None]*kn,axis=-1); knob=np.maximum(ra-.0105-.0008*np.cos(12*np.arctan2(x,(q[...,1]*np.cos(.72)-q[...,2]*np.sin(.72)))),np.abs(al)-.010); D2=np.minimum(D2,knob)
    # screws, snaps and the ear-cup plate
    for c in ((.106,.040,.036),(.098,.052,-.070),(.092,-.066,.030)): D2=np.minimum(D2,ell(s,c,(.0075,.0055,.0055)))
    pl=np.maximum(np.linalg.norm(s-np.array([.133,-.038,-.012]),axis=-1)-.018,np.abs(shell(.0015))-.002); D2=sm(D2,pl,.0015)
    tr=trim; Hs=reg; kn_=knob
    from scipy.ndimage import map_coordinates as mc
    def col(P):
        u=((P-lo)/h).T; t=mc(tr,u,order=1); k=mc(kn_,u,order=1); i=mc(I,u,order=1); rg=mc(Hs,u,order=1); sl=mc(slot,u,order=1); cc=mc(cut,u,order=1)
        C=np.tile([.074,.079,.037],(len(P),1)); Q=np.full(len(P),.42); hs=(rg<.001); C[hs]=[.068,.073,.034]
        for m,c_,q_ in ((i<.0035,(.045,.043,.036),.9),(t<.0016,(.020,.020,.019),.62),(k<.0012,(.022,.022,.022),.4),(sl<.0012,(.02,.02,.018),.7)): C[m]=c_; Q[m]=q_
        return C,Q
    iso(gaussian_filter(D2,.55),lo,h,'helmet',col,None,lambda P:hxf(P+O))
    # smoked visor, lowered to the nose
    va=shell(-.0035); vi=shell(-.0062); vr=np.maximum(np.maximum(ax-.098+.0*y,y-brow-.012),np.maximum(-(y+.036-.30*np.clip(ax-.012,0,.1)+.010*np.exp(-(ax/.012)**2)),-(z-.030))); vis=smx(np.maximum(va,-vi),vr,.003); iso(vis,lo,h,'visor',np.array([.012,.014,.010]),.10,lambda P:hxf(P+O))
def tube(pts,r,name,c,q,n=10,xf=None,flat=None):
    from scipy.interpolate import CubicSpline
    pts=np.array(pts,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; m=max(8,int(t[-1]/.004)); cs=CubicSpline(t,pts); u=np.linspace(0,t[-1],m); P=cs(u); D=cs(u,1); D/=np.linalg.norm(D,axis=1)[:,None]
    N=np.zeros_like(P); a=np.array([0,1,.01]) if abs(D[0]@[0,1,0])<.9 else np.array([1,0,0.]); 
    for i in range(m): a=a-(a@D[i])*D[i]; a/=np.linalg.norm(a); N[i]=a
    B=np.cross(D,N); th=np.linspace(0,2*np.pi,n,endpoint=False); rr=r(u/t[-1]) if callable(r) else np.full(m,r); f=flat or 1
    X=(P[:,None]+rr[:,None,None]*(np.cos(th)[None,:,None]*N[:,None]*f+np.sin(th)[None,:,None]*B[:,None])).reshape(-1,3); Fa=[]
    for i in range(m-1):
        for j in range(n): k=(j+1)%n; A,B_,C_,D_=i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j; Fa+=[[A,C_,B_],[A,D_,C_]]
    for e,o in ((0,1),(m-1,0)): 
        X=np.r_[X,[P[e]]]; z=len(X)-1
        for j in range(n): k=(j+1)%n; Fa.append([z,e*n+j,e*n+k] if o else [z,e*n+k,e*n+j])
    Y=xf(X) if xf else X; out[name]=dict(P=Y.astype(np.float32),F=np.array(Fa,np.int32),C=np.tile(c,(len(X),1)).astype(np.float32),Q=np.full(len(X),q,np.float32),R=X.astype(np.float32))
def bits():
    f=lambda P:hxf(P+O); face=HB-O
    def skin_pt(x,y,o): # front of the face at x,y
        k=face[(abs(face[:,0]-x)<.010)&(abs(face[:,1]-y)<.010)&(face[:,2]>-.02)]; return np.array([x,y,(k[:,2].max() if len(k) else .06)+o])
    mo=skin_pt(.012,-.078,.016); tube([[.128,-.052,.018],[.126,-.066,.050],[.098,-.078,.088],[.055,-.082,.112],mo+[.012,0,0]],.0027,'boom',(.02,.02,.02),.5,8,f)
    tube([mo+[.016,0,-.001],mo+[.006,0,.001],mo+[-.010,.001,-.001]],lambda u:.0085*np.sqrt(np.clip(1-(2*u-1)**4,.05,1)),'mic',(.018,.018,.018),.95,14,f)
    ch=face[(abs(face[:,0])<.02)&(face[:,1]<-.09)&(face[:,1]>-.135)&(face[:,2]>.02)]; cy=ch[:,1].min(); 
    tube([[.092,-.080,.012],[.070,-.106,.024],[.038,cy-.004,.040],[0,cy-.008,.046],[-.038,cy-.004,.040],[-.070,-.106,.024],[-.092,-.080,.012]],.0085,'chin',(.05,.052,.030),.85,12,f,.18)
def cord():
    a=hxf(np.array([[.074,-.095,-.070],[.078,-.120,-.082]])+O); K=d['P'][(abs(d['R'][:,0]-.105)<.02)]; b=[]
    for y_ in (.16,.07,-.02): k=K[(abs(K[:,1]-y_)<.02)]; b.append(np.array([.078+.010*np.sin(y_*40),y_,k[:,2].min()-.062]))
    tube([a[0],a[1],b[0]+[0,.0,-.004],b[1],b[2],b[2]+[0,-.035,.020]],.0036,'cord',(.018,.018,.018),.6,8); m=b[0]+[0,-.008,-.010]
def torso(P):   # helper field: nearest cloth point, its rest position and height above it
    return None
smst=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
def vest():
    r=d['R']; t=(abs(r[:,0])<.215)&(r[:,1]>-.10); 
    # mesh normals of the draped torso, smoothed so folds do not print through the plates
    Pn=d['P'].astype(float); A=d['F']; n=np.zeros_like(Pn); fn=np.cross(Pn[A[:,2]]-Pn[A[:,0]],Pn[A[:,3]]-Pn[A[:,1]]); 
    for k in range(4): np.add.at(n,A[:,k],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; X=Pn[t]; N=n[t]; Rr=r[t]
    kt=cKDTree(X); 
    for _ in range(3): j=kt.query(X,k=60,workers=4)[1]; X=X[j].mean(1); N=N[j].mean(1); Rr=Rr[j].mean(1); kt=cKDTree(X)
    N/=np.linalg.norm(N,axis=1)[:,None]; h=.0028; lo=X.min(0)-.06; g=grid(lo,X.max(0)+.06,h); q=g.reshape(-1,3); dd,j=kt.query(q,k=8,workers=4,distance_upper_bound=.075); ok=np.isfinite(dd[:,0]); j=np.where(np.isfinite(dd),j,j[:,:1]); w=1/(np.where(np.isfinite(dd),dd,9)**2+1e-6)
    j[~ok]=0; w/=w.sum(1)[:,None]; H=np.full(len(q),.08,np.float32); H[ok]=np.einsum('ik,ik->i',w[ok],np.einsum('ikl,ikl->ik',q[ok][:,None]-X[j[ok]],N[j[ok]])); rx=np.zeros((len(q),3),np.float32); rx[ok]=np.einsum('ik,ikl->il',w[ok],Rr[j[ok]]); sh=g.shape[:3]
    H=H.reshape(sh); x,y,z=[gaussian_filter(rx[:,k].reshape(sh),.8) for k in range(3)]; ax=abs(x); zc=.5*(r[t][:,2].min()+r[t][:,2].max()); fr=z>zc-.01; okk=ok.reshape(sh)
    top=rig.head[rig.idx['neck01']][1]; print('neck y',top,'zc',zc)
    slab=lambda a,b:np.abs(H-(a+b)/2)-(b-a)/2
    rr=lambda u,v,hw,hh,c:(lambda a,b:np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-c)(np.abs(u)-hw+c,np.abs(v)-hh+c)
    y0=top-.265; fm=rr(x,y-y0,.150-.030*np.clip((y-y0)/.2,0,1),.200,.05); fm=smx(fm,-(np.hypot(x,(y-(top-.035))*1.05)-.075),.02); bm=rr(x,y-y0+.0,.152-.02*np.clip((y-y0)/.2,0,1),.205,.05); bm=smx(bm,-(np.hypot(x,y-(top-.012))-.062),.02)
    reg=np.where(fr,fm,bm); bow=.034+.006*np.cos(np.clip(x/.15,-1,1)*1.5); plate=smx(np.maximum(slab(.001,.030)*1.,0)*0+np.maximum(H-bow+.0,-(H-.001)),reg,.016)
    bind=np.sqrt((reg+.004)**2+(H-bow*.62)**2)-.0062                                # bound edge
    D=sm(plate,bind,.003)
    pk=np.where(fr,rr(x,y-(y0-.075),.108,.070,.012),9); D=sm(D,smx(slab(.02,.043),pk,.005),.0015); fl=np.where(fr,rr(x,y-(y0-.022),.112,.026,.008),9); D=np.minimum(D,smx(slab(.02,.0475),fl,.004))
    st=np.maximum(np.abs(ax-.088+.0*y)-.024,top-.13-y); strap=smx(slab(.001,.014),st,.004); D=sm(D,strap,.004)
    pad=np.maximum(np.maximum(np.abs(ax-.090)-.032,np.abs(z-zc)-.055),top-.06-y); D=sm(D,smx(slab(.001,.016),pad,.008),.004)
    for yy,ww in ((y0-.045,.026),(y0-.135,.026)): D=sm(D,smx(slab(.001,.011),np.maximum(np.abs(y-yy)-ww,.10-ax),.003),.003)
    # quilting line round the back plate, a stowage flap low down, and the gunner's safety harness worn over everything
    q1=np.where(fr,9,np.abs(reg+.022)-.0011); D=smx(D,-np.maximum(q1,np.abs(H-bow)-.0035),.0015)
    lf=np.where(fr,9,rr(x,y-(y0-.150),.118,.030,.008)); D=np.minimum(D,smx(np.maximum(H-bow-.0035,-(H-.02)),lf,.003))
    big=np.maximum(np.where(reg<0,bow*smst(-reg/.022),0),.004)
    wb=np.minimum(np.abs(y-(y0-.075))-.022,np.where(fr,9,np.maximum(np.abs(ax-.052-.10*np.clip(y-(y0-.075),0,.4))-.0215,(y0-.075)-y))); wb=np.maximum(wb,np.where(fr,.0,-1)*0+np.where(fr&(y>y0),9,-9))
    web=smx(np.abs(H-big-.0015)-.0022,wb,.0012); web=np.where(okk,web,.05); rib=.00045*np.cos(np.where(np.abs(y-(y0-.075))<.0225,y,x)*2*np.pi/.0055); D=np.minimum(D,web+rib)
    # buckle and ring where the straps meet at the back
    bk=np.where(fr,9,np.maximum(np.maximum(np.abs(x)-.030,np.abs(y-(y0-.075))-.029),-(np.maximum(np.abs(x)-.021,np.abs(y-(y0-.075))-.0195)))); bk=smx(np.abs(H-big-.006)-.0028,bk,.0012); bk=np.where(okk,bk,.05); D=np.minimum(D,bk)
    D=np.where(okk,D,.05)
    from scipy.ndimage import map_coordinates as mc
    def col(P):
        u=((P-lo)/h).T; f_=lambda a:mc(a.astype(np.float32),u,order=1); C=np.tile([.050,.057,.031],(len(P),1)); Q=np.full(len(P),.86); Bd=f_(bind); S_=f_(st); H_=f_(H); rg=f_(reg)
        m=(rg>.004); C[m]=[.044,.049,.026]; m=Bd<.0012; C[m]=[.031,.034,.019]; m=f_(q1)<.0006; C[m]=[.033,.036,.019]; m=f_(web)<.0016; C[m]=[.092,.085,.046]; Q[m]=.92; m=f_(bk)<.0014; C[m]=[.045,.045,.043]; Q[m]=.38; return C,Q
    iso(gaussian_filter(D,.6),lo,h,'vest',col,None)
def boots():
    B=V[bi]; an=rig.head[rig.idx['foot.L']]; ft=(B[:,1]<an[1]+.17)&(B[:,0]>0)
    b=B[ft]; k2=cKDTree(b); lo=b.min(0)-.03; h=.003; g=grid(lo,b.max(0)+[.03,.0,.03],h)
    # signed distance by nearest-vertex normals of a dense body patch
    vm={int(a):i for i,a in enumerate(bi)}; n=np.zeros_like(V); 
    for i in np.where(G=='body')[0]:
        f=F[i]; nn=np.cross(V[f[2]]-V[f[0]],V[f[-1]]-V[f[1]]); n[f]+=nn
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; nb=n[bi][ft]; dd,j=k2.query(g.reshape(-1,3),k=4,workers=4); w=1/(dd**2+1e-6); w/=w.sum(1)[:,None]; D=np.einsum('ik,ik->i',w,np.einsum('ikl,ikl->ik',g.reshape(-1,3)[:,None]-b[j],nb[j])).reshape(g.shape[:3])
    D=gaussian_filter(D,2.6)-.0075; y=g[...,1]; x=g[...,0]; z=g[...,2]; flo=b[:,1].min()
    foot2=D[:,int((an[1]-.045-lo[1])/h)]; low=D[:,int((flo+.022-lo[1])/h)]; ol=gaussian_filter(np.minimum(foot2+.004,low),2)[:,None,:]-.003
    ol=np.where(z>an[2]+.03,low[:,None,:]-.004,ol); sole=np.maximum(ol,np.abs(y-(flo-.004))-.013); cl=np.maximum(np.abs(((z-lo[2])%.018)-.009)-.005,y-(flo-.008)); sole=smx(sole,-np.maximum(cl,-9),.002)
    up=np.maximum(D,-(y-(flo+.004))); A=sm(up,sole,.004)
    # laces up the front
    fz=np.maximum(np.abs(x-an[0])-.020,-(z-an[2]-.015)); lace=np.maximum(np.maximum(np.abs(((y+.35*(z-an[2]))%.017)-.0085)-.0024,np.abs(D-.002)-.0022),np.maximum(fz,an[1]-.02-y)); A=np.minimum(A,lace)
    from scipy.ndimage import map_coordinates as mc
    def col(P):
        yy,zz=P[:,1],P[:,2]; C=np.tile([.020,.018,.016],(len(P),1)); Q=np.full(len(P),.55); cv=(yy>an[1]+.005)|((yy>flo+.045)&(abs(zz-an[2]-.03)<.045)); C[cv]=[.058,.062,.031]; Q[cv]=.9; u=((P-lo)/h).T; la=mc(lace,u,order=1)<.0012; C[la]=[.03,.032,.02]; Q[la]=.9; mud=np.clip(1-(yy-flo)/.05,0,1)[:,None]*.26; return C*(1-mud)+np.array([.085,.052,.032])*mud,Q
    P,Fa,_,_=marching_cubes(gaussian_filter(A,.6),0,spacing=(h,)*3)
    W=rig.W[bi]; kk=cKDTree(B)
    for s,sd in (('L',1),('R',-1)):
        X=P+lo; X=X*[sd,1,1]; dd,j=kk.query(X,k=6); w=1/(dd**2+1e-5); w/=w.sum(1)[:,None]; ww=np.einsum('ik,ikb->ib',w,W[j]); 
        for t in rig.names:
            if t.startswith('toe'): ww[:,rig.idx['foot.'+s]]+=ww[:,rig.idx[t]]; ww[:,rig.idx[t]]=0
        Z=np.einsum('bij,vj->vbi',R,X)-np.einsum('bij,bj->bi',R,rig.head)[None]+T[None]; Y=np.einsum('vb,vbi->vi',ww,Z); C,Q=col(P+lo); f=Fa if sd>0 else Fa[:,::-1]
        a,b_,c=Y[f[:,0]],Y[f[:,1]],Y[f[:,2]]; m=Y.mean(0)
        if np.einsum('ij,ij->i',a-m,np.cross(b_-m,c-m)).sum()<0: f=f[:,::-1]
        out['boot'+s]=dict(P=Y.astype(np.float32),F=f.astype(np.int32),C=C.astype(np.float32),Q=Q.astype(np.float32),R=(P+lo).astype(np.float32)); print('boot'+s,len(Y))
for fn in (helmet,bits,cord,vest,boots):
    t0=time.time(); fn(); print(fn.__name__,round(time.time()-t0,1),flush=True)
np.savez('gear.npz',**{f'{k}_{q}':v[q] for k,v in out.items() for q in v})
