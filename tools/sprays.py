# python3 tools/sprays.py <baked dir> <tex dir in> <tex dir out>
import sys,numpy as np
from PIL import Image
src,ti,to=sys.argv[1:4]
L=lambda f,m:np.asarray(Image.open(f).convert(m)).astype(np.float32)
C,A,N=L(ti+'/fol_c.webp','RGB').copy(),L(ti+'/fol_a.webp','L').copy(),L(ti+'/fol_n.webp','RGB').copy()
def down(x):h=x.shape[0]//512;return x.reshape(512,h,512,h,-1).mean((1,3))
def fill(col,a):  # push colour outward so mip levels never pull in background
    p=col*a[...,None];w=a.copy();out=np.where(a[...,None]>.02,p/np.maximum(w,1e-4)[...,None],0);lv=[(p,w)]
    while lv[-1][1].shape[0]>1:
        q,v=lv[-1];n=q.shape[0]//2;lv.append((q.reshape(n,2,n,2,3).mean((1,3)),v.reshape(n,2,n,2).mean((1,3))))
    acc=lv[-1][0]/max(lv[-1][1].max(),1e-4)
    for q,v in lv[-2::-1]:
        acc=acc.repeat(2,0).repeat(2,1);k=np.clip(v*8,0,1)[...,None];acc=np.where(v[...,None]>1e-4,q/np.maximum(v,1e-4)[...,None],0)*k+acc*(1-k)
    return np.where(a[...,None]>.5,out,acc)
for i in range(8):
    c,n=L(f'{src}/{i}_c.png','RGBA'),L(f'{src}/{i}_n.png','RGBA');a=down(c[...,3:]/255)[...,0]
    lin=down((c[...,:3]/255)**2*(c[...,3:]/255))/np.maximum(a,1e-4)[...,None];nn=down(n[...,:3]*(n[...,3:]/255))/np.maximum(a,1e-4)[...,None]
    lin=fill(lin,a);nn=fill(nn,a);srgb=np.where(lin<.0031308,lin*12.92,1.055*np.maximum(lin,1e-6)**(1/2.4)-.055)*255
    s=np.s_[0:512,i*512:i*512+512];C[s]=srgb;A[s]=a*255;N[s]=nn
    print(i,'cover',(a>.5).mean().round(2),'mean',srgb[a>.5].mean(0).round())
S=lambda x,m,f,q:Image.fromarray(np.clip(x+.5,0,255).astype(np.uint8),m).save(to+f,quality=q,method=6)
S(C,'RGB','/fol_c.webp',86);S(A,'L','/fol_a.webp',88);S(N,'RGB','/fol_n.webp',88)
