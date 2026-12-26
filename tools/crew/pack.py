# textures to webp, meshes to the game's packed json
import numpy as np,json,base64,sys
from PIL import Image
D='../../'; o=json.load(open(D+'models/craft.json')); print({k:(v.keys() if hasattr(v,'keys') else v) for k,v in list(o.items())[:1]})
L={k:v for g in('head','body') for k,v in np.load(f'low_{g}.npz').items()}; B=lambda a:base64.b64encode(a.tobytes()).decode(); out={}
srgb=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055)
im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
for g in ('head','body'):
    P,U,N,F=[L[g+'_'+k] for k in 'PUNF']; 
    if g=='head':   # the tee shirt and neck root would swing out through the collar when the head turns
        k=[int(x) for x in __import__('re').findall(r"'\w+', (\d+)",[l for l in open('bk_head.log') if l.startswith('head verts')][0])]; ft=np.arange(len(F))>=sum(k[:5]); q=P[F]; cut=ft&((q[...,1]<.262)&(abs(q[...,0])>.058)).any(1); print('collar trim',cut.sum()); F=F[~cut]
    P=P*np.array([-1,1,-1])+np.array([-.62,0,0]); N=N*np.array([-1,1,-1])   # gunner space -> airframe space, left door
    lo=P.min(0); s=float((P-lo).max()); out['crew_'+g]=dict(n=len(P),lo=[round(float(v),5) for v in lo],s=round(s,5),p=B(np.round((P-lo)/s*65535).astype(np.uint16)),nm=B(np.round(N*127).astype(np.int8)),uv=B(np.round(np.clip(U,0,1)*np.array([1,1])*65535).astype(np.uint16)),w=0,i=B(F.astype(np.uint16).ravel()))
    c,q,n,a=[np.load(f'bk_{g}_{k}.npy') for k in 'cqna']; a=a[...,:1]; q=q[...,:1]
    from scipy.ndimage import distance_transform_edt as edt
    from scipy.ndimage import binary_dilation as bd; miss=c.sum(-1)<2e-3; flip=(n[...,2]<.72)&~miss; bad=bd(miss,iterations=2)|bd(flip,iterations=3); print('flipped',round(float(flip.mean()),4)); j=edt(bad,return_distances=False,return_indices=True); print(g,'unbaked',round(float(bad.mean()),3)); c=c[j[0],j[1]]; q=q[j[0],j[1]]; n=n[j[0],j[1]]; a=a[j[0],j[1]]
    half=lambda x,on=True:x.resize((min(1024,x.width),)*2,Image.LANCZOS) if on else x
    if g=='body':   # jungle boots: black leather under the dust, not brown
        from PIL import ImageDraw
        from scipy.ndimage import gaussian_filter
        k=[int(x) for x in __import__('re').findall(r"'\w+', (\d+)",[l for l in open('bk_body.log') if l.startswith('body verts')][0])]; R=c.shape[0]; mk=Image.new('L',(R,R)); d_=ImageDraw.Draw(mk)
        for t in L['body_F'][sum(k[:2]):]: d_.polygon([(float(L['body_U'][v][0]*R),float((1-L['body_U'][v][1])*R)) for v in t],fill=255,outline=255,width=5)
        w=(np.asarray(mk)/255.)[...,None]; g_=c.mean(-1,keepdims=True); print('boot texels',round(float(w.mean()),3)); c=c*(1-w)+w*(.30*c+.18*g_*np.array([1,.95,.85])); q=q*(1-w)+w*np.clip(q-.12,.3,1)
    half(im(srgb(c)),g=='body').save(f'{D}tex/crew_{g}_c.webp',quality=86,method=6); half(im(np.concatenate([.2+.8*a,q,0*q],-1))).save(f'{D}tex/crew_{g}_r.webp',quality=80,method=6); im(n).save(f'{D}tex/crew_{g}_n.webp',quality=88,method=6)
# which triangles of the airframe were the old figures
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
d=json.load(open('scene.json'))['huey']; P=np.array(d['p']).reshape(-1,3); I=np.array(d['i']).reshape(-1,3); _,u=np.unique(P.round(4),axis=0,return_inverse=True); J=u.ravel()[I]; n=J.max()+1; _,l=cc(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(n,n))); C=l[J[:,0]]; dead=np.zeros(len(I),bool)
for c in np.unique(C):
    q=P[I[C==c].ravel()]; a,b=q.min(0),q.max(0); m=abs((a+b)/2)
    gun=a[0]>-.93 and b[0]<-.3 and m[2]>.5 and b[1]<.6 and a[1]>-.83 and not(a[0]<-.76 and b[1]<-.3 and max(abs(a[2]),abs(b[2]))<.95 and (b[0]-a[0]>.3 or b[0]<-.77))
    pil=a[0]>1.4 and b[0]<2.3 and b[1]<.6 and a[1]>-.83 and m[2]<.85 and not(b[0]-a[0]<.06 and b[1]-a[1]>.5) 
    if gun or pil: dead|=C==c
r=[];k=np.flatnonzero(np.diff(np.r_[0,dead.astype(int),0])); r=[[int(a),int(b-a)] for a,b in zip(k[::2],k[1::2])]; print('dropped',dead.sum(),'runs',len(r)); out['drop']=r
json.dump(out,open(D+'models/crew.json','w'),separators=(',',':'))
