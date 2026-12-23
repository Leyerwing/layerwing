"""Umrisse aus einem Netzschnitt: Strecken zu geschlossenen Linien verbinden, gleichmäßig abtasten, glätten"""
import numpy as np
from schnitt import schnitt,laden
def linien(S,ax,tol=.35):
    if getattr(S,'ndim',0)<3:return []
    k=[i for i in range(3) if i!=ax];seg=S[:,:,k].astype(float);seg=seg[np.linalg.norm(seg[:,0]-seg[:,1],axis=1)>1e-6];frei=np.ones(len(seg),bool);L=[]
    while frei.any():
        i=np.flatnonzero(frei)[0];frei[i]=False;p=[seg[i,0],seg[i,1]]
        for ende in (0,1):
            while True:
                q=p[-1] if ende==0 else p[0];idx=np.flatnonzero(frei)
                if not len(idx):break
                d0=np.linalg.norm(seg[idx,0]-q,axis=1);d1=np.linalg.norm(seg[idx,1]-q,axis=1);j0,j1=d0.argmin(),d1.argmin()
                if min(d0[j0],d1[j1])>tol:break
                if d0[j0]<=d1[j1]:i=idx[j0];n=seg[i,1]
                else:i=idx[j1];n=seg[i,0]
                frei[i]=False
                p.append(n) if ende==0 else p.insert(0,n)
        L.append(np.array(p))
    return sorted(L,key=lambda a:-np.linalg.norm(np.diff(a,axis=0),axis=1).sum())
def gleich(p,ds=.8,zu=True,glatt=0):
    if zu:p=np.vstack([p,p[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];m=np.r_[True,np.diff(s)>1e-9];p,s=p[m],s[m];n=max(8,int(s[-1]/ds));t=np.linspace(0,s[-1],n,endpoint=not zu)
    q=np.stack([np.interp(t,s,p[:,i]) for i in (0,1)],1)
    if glatt:
        k=np.exp(-.5*(np.arange(-4*glatt,4*glatt+1)/glatt)**2);k/=k.sum();r=len(k)//2
        e=np.vstack([q[-r:],q,q[:r]]) if zu else np.pad(q,((r,r),(0,0)),mode='edge');q=np.stack([np.convolve(e[:,i],k,'valid') for i in (0,1)],1)
    return q
if __name__=='__main__':
    T=laden('bf1')
    for y in (140,170,200,230):
        L=linien(schnitt(*T['Fluegel_rechts'],1,y),1);print(y,[(len(l),l.min(0).round(1).tolist(),l.max(0).round(1).tolist(),round(float(np.linalg.norm(np.diff(l,axis=0),axis=1).sum()),1),'zu' if np.linalg.norm(l[0]-l[-1])<.5 else 'offen') for l in L[:6]])
