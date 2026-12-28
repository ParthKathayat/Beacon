"""One limit for every car against each car's own normal, on the same practice faults. Run after train.py."""
import pickle,numpy as np,collections
from beacon_model import *;from data import cars
C=cars();fold=pickle.load(open('cv.pkl','rb'))['fold'];V=sorted(C);first=REF+NOW-1
own=lambda T,i:shift(T,i)[0]
def one(T,i): return abs(np.nanmean(med(T[i-NOW+1:i+1])))
def ev(s,t):
    e=0;l=-99
    for i in np.flatnonzero((s[1:]>t)&(s[:-1]>t)):
        if i-l>20:e+=1;l=i
    return e
for nm,fn in(('own normal',own),('one limit',one)):
    S={v:np.array([fn(C[v]['T'],i) for i in range(first,len(C[v]['T']))]) for v in V};n=sum(map(len,S.values()))
    def pick(vs,tg):
        a=np.concatenate([S[v] for v in vs]);return next(t for t in np.unique(np.quantile(a,1-np.geomspace(.3,1e-4,600))) if t>0 and 1000*sum(ev(S[v],t) for v in vs)/len(a)<=tg)
    for tg in(1,) if nm=='own normal' else(1,2,'10%'):
        thr={k:(10. if tg=='10%' else pick([v for v in V if fold[v]!=k],tg)) for k in range(5)};fa=1000*sum(ev(S[v],thr[fold[v]]) for v in V)/n
        rt=np.random.default_rng(2024);D=collections.defaultdict(list)
        for v in V:
            c=C[v];N=len(c['T'])
            for kd,ss in(('air leak',(2,3,4,6)),('air sensor reads low',(5,10,15)),('air sensor reads high',(5,10,15)),('w',(0,))):
                for sz in ss:
                    ramp=int(rt.choice([1,15]));hi=N-ramp-24
                    if hi<=first+1:continue
                    on=int(rt.integers(first+1,hi))
                    if not sz: rt.normal(1,.15,(N,1));continue
                    T=inject(c['T'],c['M'],kd,sz,on,ramp,rt);sc=[fn(T,i) for i in range(on-1,min(N,on+ramp+10))];t=thr[fold[v]]
                    D[kd,sz].append(any(sc[i]>t and sc[i-1]>t for i in range(2,len(sc))))
        print(nm,tg,'false per 1000',round(fa,2),'cars alerted',sum(ev(S[v],thr[fold[v]])>0 for v in V),'limit',{round(float(x),1) for x in thr.values()},{f'{k[0]} {k[1]}':round(100*np.mean(x)) for k,x in D.items()})
