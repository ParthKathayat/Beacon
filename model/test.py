"""Step 4. The final test, with new practice faults. Also stores the alarm limit in beacon_model.pkl."""
import pickle,json,numpy as np,collections
from beacon_model import *;from data import cars
C=cars();cv=pickle.load(open('cv.pkl','rb'));M,fold=cv['models'],cv['fold'];V=sorted(C);first=REF+NOW-1
S={v:np.array([shift(C[v]['T'],i)[0] for i in range(first,len(C[v]['T']))]) for v in V};n=sum(map(len,S.values()))
def ev(s,t):
    e=[];last=-99
    for i in np.flatnonzero((s[1:]>t)&(s[:-1]>t)):
        if i-last>20: e.append(i+1);last=i
    return e
def pick(vs,tg):
    a=np.concatenate([S[v] for v in vs]);return next(t for t in np.unique(np.quantile(a,1-np.geomspace(.3,1e-4,600))) if t>0 and 1000*sum(len(ev(S[v],t)) for v in vs)/len(a)<=tg)
thr={k:pick([v for v in V if fold[v]!=k],1) for k in range(5)};al=[(v,e+first) for v in V for e in ev(S[v],thr[fold[v]])]
print('false alarms',len(al),'per 1000 trips',round(1000*len(al)/n,2),'cars',len({v for v,_ in al}),'limits',{k:round(float(t),2) for k,t in thr.items()})
SIZES={'air leak':[2,3,4,6],'air sensor reads low':[5,10,15],'air sensor reads high':[5,10,15],'weak fuel supply (never trained on)':[0]}
def simple(d):
    m=np.nanmean(d);r=(np.nanmean(d[:2])-np.nanmean(d[2:]))/abs(m)
    return 'air sensor reads high' if m<0 else 'air leak' if r>.35 else 'not sure' if r<-.35 else 'air sensor reads low'
rt=np.random.default_rng(2024);D=collections.defaultdict(list);R=[]            # brand-new faults, not used before
for v in V:
    c=C[v];N=len(c['T'])
    for kd,ss in SIZES.items():
        for sz in ss:
            ramp=int(rt.choice([1,15]));hi=N-ramp-24
            if hi<=first+1: continue
            on=int(rt.integers(first+1,hi))
            if sz: T=inject(c['T'],c['M'],kd,sz,on,ramp,rt)
            else:
                ramp=1;F=np.interp(c['M']/np.nanmedian(c['M'][:,0]),[1,3,8,14],[0,3,12,20]);T=c['T'].copy();T[on:]=(np.round((T+np.nan_to_num(F)*rt.normal(1,.15,(N,1)))/STEP)*STEP)[on:]
            t=thr[fold[v]];sc=[shift(T,i)[0] for i in range(on-1,min(N,on+ramp+10))];h=[i for i in range(2,len(sc)) if sc[i]>t and sc[i-1]>t];D[(kd,sz)].append(bool(h))
            if h:
                a=on-1+h[0];e=min(N-1,a+10);ref=T[a-NOW-REF+1:a-NOW+1];m=M[fold[v]]
                R.append((kd,name([cause(m,T,c['oat'],a)]),name([cause(m,T,c['oat'],x,a) for x in range(a,e+1)]),simple(shift(T,a)[1]),simple(shift(T,e,ref)[1]),h[0]-1 if ramp==1 else np.nan))
print({f'{k} {s}':f'{100*np.mean(x):.0f}% of {len(x)}' for (k,s),x in D.items()});print('median trips from fault to alarm (sudden faults)',np.nanmedian([r[5] for r in R]))
Z={}
for w,i in(('ML at alarm',1),('ML 10 trips later',2),('simple rule at alarm',3),('simple rule 10 later',4)):
    o={}
    for k in SIZES: q=[r[i] for r in R if r[0]==k];o[k]=dict(right=round(100*np.mean([x==k for x in q])),unsure=round(100*np.mean([x=='not sure' for x in q])),wrong=round(100*np.mean([x not in(k,'not sure') for x in q])))
    Z[w]=o;print(w,{k:tuple(x.values()) for k,x in o.items()})
d=pickle.load(open('beacon_model.pkl','rb'));pickle.dump(dict(model=d['model'],limit=float(np.median(list(thr.values()))),names=NAMES,classes=CLASSES),open('beacon_model.pkl','wb'))
json.dump(dict(false_per_1000=round(1000*len(al)/n,2),alarms=len(al),trips=n,cars=len(V),caught={f'{k} {s}':round(100*np.mean(x)) for (k,s),x in D.items()},cause=Z),open('final_results.json','w'),indent=1)
new=load();c=C[478];cab=new();p=None
for i in range(len(c['T'])):
    r=cab.add(c['T'][i],c['oat'][i]);k=(r['status'],r.get('cause'))
    if k!=p: print('car 478 trip',i+1,'day',round(c['day'][i]),r);p=k
print('end',r,'| fixed 10% limit first over at trip',next((i+1 for i in range(9,len(c['T'])) if abs(np.nanmedian(np.nanmean(c['T'][i-9:i+1],1)))>10),None))
