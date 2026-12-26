# fine cloth detail on the draped suit: creases, seams, cargo pockets, cuffs; and the skin
import sys; sys.path.insert(0,'.')
from body import *
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.sparse import coo_matrix
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): V,F,G,rig,L=pose()
RNG=np.random.default_rng(4); _v=[gaussian_filter(RNG.standard_normal((64,64,64)),1.1,mode='wrap') for _ in range(3)]; _v=[v/v.std() for v in _v]
def noise(P,f,k=0): return map_coordinates(_v[k],(P*f).T%64,order=1,mode='grid-wrap')
def splitn(F,n):
    F=np.asarray(F); e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel().reshape(4,-1); m=len(F); E=inv+n; C=np.arange(m)+n+len(u)
    cnt=np.bincount(inv.ravel(),minlength=len(u))
    # Catmull-Clark
    FP=coo_matrix((np.full(4*m,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n)).tocsr(); EM=coo_matrix((np.full(2*len(u),.5),(np.repeat(np.arange(len(u)),2),u.ravel())),(len(u),n)).tocsr()
    ef=coo_matrix((np.full(4*m,1.),(inv.ravel(),np.tile(np.arange(m),4))),(len(u),m)).tocsr(); inn=cnt==2
    from scipy.sparse import diags,vstack
    EP=diags(np.where(inn,.5,1.))@EM+diags(np.where(inn,.25,0.))@(ef@FP)
    val=np.bincount(F.ravel(),minlength=n); vf=coo_matrix((np.ones(4*m),(F.ravel(),np.repeat(np.arange(m),4))),(n,m)).tocsr(); ve=coo_matrix((np.ones(2*len(u)),(u.ravel(),np.repeat(np.arange(len(u)),2))),(n,len(u))).tocsr(); vn=np.asarray(ve.sum(1)).ravel()
    bd=np.zeros(n,bool); bd[u[~inn].ravel()]=True; iv=1/np.maximum(val,1)
    VP=diags(np.where(bd,0,iv*iv))@(vf@FP)+diags(np.where(bd,0,2*iv/np.maximum(vn,1)))@(ve@EM)+diags(np.where(bd,1,(val-3)*iv))
    O=np.stack([np.c_[F[:,j],E[j],C,E[j-1]] for j in range(4)],1).reshape(-1,4); return vstack([VP,EP,FP]).tocsr(),O
def normals(P,F):
    n=np.zeros_like(P); f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for k in range(4): n+=np.stack([np.bincount(F[:,k],f[:,c],len(P)) for c in range(3)],1)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def suit():
    d=np.load('cloth.npz'); P=d['P'].astype(float); R=d['R'].astype(float); Fa=d['F']
    for _ in range(2): S,Fa=splitn(Fa,len(P)); P=S@P; R=S@R
    N=normals(P,Fa); J=lambda n:rig.head[rig.idx[n]]; D=np.zeros(len(P)); C=np.tile([.066,.073,.033],(len(P),1)); seamc=np.zeros(len(P)); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    line=lambda v,w:np.exp(-(v/w)**2)
    sx=np.where(R[:,0]>=0,1.,-1.); Q=R*np.c_[sx,np.ones((len(R),2))]
    def limb_(a,b,c):   # along-limb coordinate, angle round it
        ax=np.where(((Q-b)@(b-a)>0)[:,None],0,0)
        u1=(b-a)/np.linalg.norm(b-a); u2=(c-b)/np.linalg.norm(c-b); t1=(Q-a)@u1; l1=np.linalg.norm(b-a); lo=t1>l1; t=np.where(lo,l1+(Q-b)@u2,t1); base=np.where(lo[:,None],b+((Q-b)@u2)[:,None]*u2,a+t1[:,None]*u1); o=Q-base; f=np.array([0,0,1.]); u=np.where(lo[:,None],u2,u1); f=f-(u@f)[:,None]*u; f/=np.linalg.norm(f,axis=1)[:,None]; r=np.cross(u,f); return t,np.arctan2((o*r).sum(1),(o*f).sum(1)),l1,l1+np.linalg.norm(c-b)
    sh,el,wr=J('upperarm01.L'),J('lowerarm01.L'),J('wrist.L'); hp,kn,an=J('upperleg01.L'),J('lowerleg01.L'),J('foot.L')
    ta,aa,la,wa=limb_(sh,el,wr); tl,al,ll,wl=limb_(hp,kn,an); arm=st(.165,.20,Q[:,0])*(Q[:,1]>hp[1]+.12); leg=st(hp[1]-.02,hp[1]-.07,Q[:,1])*(1-arm); tor=1-np.maximum(arm,leg)
    # creases that run round the limb, wandering, gathered at the joints
    def crease(t,a,k,seed):
        X=np.c_[t*k+.35*np.cos(a+seed*sx),1.15*np.cos(a)+2.2*sx,1.15*np.sin(a)]; X=X+.35*np.c_[noise(X,1.7,1),noise(X,1.7,2),0*t]; r=noise(X,1.,0); return (1-np.minimum(np.abs(r)*1.5,1))**2.0-.25
    ga=.45+.9*np.exp(-((ta-la)/.075)**2)+.8*np.exp(-((ta-wa+.05)/.045)**2)+.55*np.exp(-((ta-.03)/.05)**2); gl=.35+.9*np.exp(-((tl-ll)/.09)**2)+.9*np.exp(-((tl-wl+.09)/.07)**2)+.6*np.exp(-((tl-.05)/.06)**2)
    D+=arm*ga*(.0026*crease(ta,aa,34,1.)+.0011*crease(ta,aa,78,2.3)); D+=leg*gl*(.0034*crease(tl,al,24,.7)+.0014*crease(tl,al,58,1.9)); D+=tor*(.0014*(1-np.minimum(abs(noise(R*[9,26,9],1.,1)),1))**2)
    D+=.00045*noise(R,95,2)+.0008*noise(R,34,0)
    def seam(v,m,k=1.):      # a felled seam: ridge with a stitch line each side, puckered
        nonlocal D,seamc; pk=.6+.5*noise(R,170,1); D+=m*k*(.0011*line(v,.0042)*pk-.0008*line(np.abs(v)-.0062,.0011)); seamc=np.maximum(seamc,m*line(v,.0050))
    seam((((aa-2.4+np.pi)%(2*np.pi))-np.pi)*.05,arm); seam((((al-1.55+np.pi)%(2*np.pi))-np.pi)*.075,leg); seam((((al+1.55+np.pi)%(2*np.pi))-np.pi)*.075,leg*.8); seam(Q[:,0]-.182-.02*np.cos((Q[:,1]-sh[1])*14),1-leg); seam(Q[:,0],tor); seam(tl-wl+.105,leg*.7)
    # buttoned cuff
    cf=ta-(wa-.062); D+=arm*(.0022*st(0,.002,cf)); seam(cf+.004,arm*.8); seam(cf-.043,arm*.8)
    # cargo pocket on the outer thigh, pleated, with a flap and two buttons
    pw=(((al+1.45+np.pi)%(2*np.pi))-np.pi)*.088; pt=tl-(ll-.175)
    bx=lambda u,v,a,b:np.maximum(np.abs(u)-a,np.abs(v)-b); po=bx(pw,pt,.076,.088); D+=leg*.0055*st(.002,-.004,po); seam(po+.004,leg*.8); D-=leg*.0035*line(pw,.0022)*st(.0,-.006,po)
    fl=bx(pw,pt+.066,.080,.030); D+=leg*.0036*st(.0015,-.0015,fl); seam(fl+.004,leg*.7)
    for q in (-.045,.045): rr=np.hypot(pw-q,pt+.052); b=leg*st(.0082,.0070,rr); D+=.0026*b*(1-.5*line(rr,.0035)); C[b>.5]=[.028,.03,.017]
    # upper sleeve pencil pocket
    # colour: sun fade on the ridges, sweat and grime in the creases, dust below the knee
    v=.86+.10*noise(R,18,1)+.05*noise(R,52,2)+np.clip(D/.004,-1,1)*.10; C*=np.clip(v,.55,1.35)[:,None]; C*=(1-.30*seamc)[:,None]; C=C*(1+.10*np.clip(noise(R,7,0),-1,1)[:,None]*[1.,.55,.2])
    sw=tor*np.clip(.6*noise(R,11,2)+.7,0,1)*.28; C*=(1-sw)[:,None]
    du=leg*st(ll-.05,wl,tl)*np.clip(.55+.4*noise(R,22,0),0,1)*.62; C=C*(1-du[:,None])+np.array([.125,.078,.045])*du[:,None]; gr=arm*st(wa-.12,wa,ta)*.22*np.clip(.8+.6*noise(R,30,1),0,1); C*=(1-gr)[:,None]
    P=P+N*D[:,None]; Qr=.90-.06*np.clip(sw*3,0,1); return P,Fa,C,np.full(len(P),1.)*Qr
def face():
    fb=[F[i] for i in np.where(G=='body')[0]]; hy=rig.head[rig.idx['neck01']][1]-.135; k=[f for f in fb if V[f][:,1].min()>hy and abs(V[f][:,0]).max()<.135]; k=[f if len(f)==4 else f+[f[2]] for f in k]; u,inv=np.unique(np.array(k),return_inverse=True); Fa=inv.reshape(-1,4); X=rig.skin(V,L)[u]; R=V[u]
    for _ in range(2): S,Fa=splitn(Fa,len(X)); X=S@X; R=S@R
    O=np.load('head.npz')['O']; q=R-O; ax=abs(q[:,0]); y,z=q[:,1],q[:,2]; C=np.tile([.285,.176,.124],(len(X),1)); g=lambda cx,cy,sx_,sy:np.exp(-((ax-cx)/sx_)**2-((y-cy)/sy)**2)*(z>.03)
    red=.55*g(.036,-.030,.020,.018)+.7*g(0,-.030,.014,.014); C*=1-red[:,None]*[.02,.22,.24]
    J=lambda n:rig.head[rig.idx[n]]; ly=J('oris01')[1]-O[1] if 'oris01' in rig.idx else -.07; lip=np.clip(1.5*g(0,ly,.022,.0062),0,1)*(z>.085); C=C*(1-.55*lip[:,None])+np.array([.235,.095,.075])*.55*lip[:,None]; print('lip y',ly)
    be=np.clip((-y-.040)/.03,0,1)*np.clip((.115-ax*1.0+.0)/.03,0,1)*np.clip((y+.150)/.03,0,1)*(z>-.02)*(1-lip); sp=np.clip(.5+.55*noise(R,700,0),0,1); C*=1-(be*(.16+.34*sp))[:,None]*[.75,.85,.8]
    C*=(.95+.045*noise(R,60,1)+.035*noise(R,260,2))[:,None]; gr=np.clip(.35+.5*noise(R,24,2),0,1)*.16; C*=(1-gr)[:,None]; tee=np.clip((rig.head[rig.idx['neck01']][1]-.022-.18*np.clip(R[:,2]-.02,0,.1)-R[:,1])/.0015,0,1); C=C*(1-tee[:,None])+np.array([.045,.052,.026])*tee[:,None]; N=normals(X,Fa); X=X+N*(.0035*tee)[:,None]; X=X+N*(.00022*noise(R,420,1)+.00035*sp*be)[:,None]; return X,Fa,C,np.clip(.50+.06*noise(R,80,0)+.12*be,.35,.8)
if __name__=='__main__':
    o={}
    for n,f in (('suit',suit),('face',face)):
        P,Fa,C,Q=f(); o.update({n+'_P':P.astype(np.float32),n+'_F':Fa,n+'_C':C.astype(np.float32),n+'_Q':Q.astype(np.float32)}); print(n,len(P),len(Fa))
    np.savez('high.npz',**o)
