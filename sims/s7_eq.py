"""Подбор окраса сцен: пять опорных частот, усиление в дБ, чтобы соседи отличались не меньше 5,6 дБ, любые две — 3,6 (та же мера, что в s7_sound.twins)."""
import sys, json; sys.path.insert(0,"/home/user/my-site/sims")
import numpy as np
from scipy import signal
from scipy.io import wavfile
import s7_sound as Q
D=Q.D; K=Q.order(); ed=np.geomspace(60,14000,25); c=np.sqrt(ed[1:]*ed[:-1]); AN=np.array([90,250,800,2500,8000.]); B=np.stack([np.interp(np.log(c),np.log(AN),np.eye(5)[i]) for i in range(5)],1)
E=[]
for k in K:
    r,a=wavfile.read(D/f"{k}.wav"); a=a.astype(float)/(32768 if a.dtype==np.int16 else 1); f,_,Z=signal.stft(a.mean(1),r,nperseg=1536,noverlap=1296,boundary=None,padded=False); p=(np.abs(Z)**2).mean(1); E.append(np.array([p[(f>=u)&(f<w)].sum() for u,w in zip(ed,ed[1:])]))
E=np.array(E); n=len(K); lo=np.array([-4,-5,-5,-5,-6.]); hi=np.array([3,5,5,5,4.5]); G=np.zeros((n,5)); need=np.full((n,n),3.65); 
for i in range(n-1): need[i,i+1]=need[i+1,i]=5.7
np.fill_diagonal(need,0)
mel=lambda e,g: 10*np.log10((v:=e*10**((B@g)/10))/v.sum()+1e-6)
M=np.array([mel(e,g) for e,g in zip(E,G)])
def cost(i,g):
    m=mel(E[i],g); d=np.sqrt(((M-m)**2).mean(1)); d[i]=99; return (np.maximum(0,need[i]-d)**2).sum()*4+.010*(g**2).sum()
rg=np.random.default_rng(1); T=1.0
for it in range(260):
    for i in rg.permutation(n):
        best=cost(i,G[i]); 
        for _ in range(14):
            g=np.clip(G[i]+rg.normal(0,2.2 if it<120 else .8,5)*(rg.random(5)<.6),lo,hi); v=cost(i,g)
            if v<best: best,G[i]=v,g
        M[i]=mel(E[i],G[i])
X=np.array([[np.sqrt(((M[a]-M[b])**2).mean()) if a!=b else 99 for b in range(n)] for a in range(n)])
print("соседи мин",round(min(X[i,i+1] for i in range(n-1)),2),"любые мин",round(X.min(),2),"среднее |усиление|",round(np.abs(G).mean(),2))
print("EQ = dict("+", ".join(f"{k}=({', '.join(f'{v:.1f}'.rstrip('0').rstrip('.') for v in g)})" for k,g in zip(K,G))+")")
