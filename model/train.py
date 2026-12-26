"""Step 3. Train on real trips with practice faults added. Each car is scored by a model that never saw it."""
import numpy as np,pickle,json
from sklearn.ensemble import HistGradientBoostingClassifier as H
from sklearn.model_selection import KFold
from beacon_model import *;from data import cars
C=cars();V=np.array(sorted(C));rng=np.random.default_rng(7)
SIZES={'air leak':[2,3,4,6],'air sensor reads low':[5,10,15],'air sensor reads high':[5,10,15]}
def seq(T,c,idx): return np.array([features(T,c['oat'],i) for i in idx])
clean={v:seq(C[v]['T'],C[v],range(REF+NOW-1,len(C[v]['T']))) for v in V}
X,y,g=[],[],[]                                       # training examples
for v in V:
    c=C[v];n=len(c['T']);X.append(clean[v]);y+= [0]*len(clean[v]);g+=[v]*len(clean[v])
    for r in range(9):
        k=list(SIZES)[r%3];sz=rng.uniform(1.8,6.5) if k=='air leak' else rng.uniform(4,17);on=int(rng.integers(REF,n-8));ramp=int(rng.choice([1,10,30]))
        T=inject(c['T'],c['M'],k,sz,on,ramp,rng);idx=[i for i in range(max(on+NOW-1,REF+NOW-1),min(n,on+70)) if (i-on+1)/ramp>=.5]
        if idx:
            idx=rng.choice(idx,min(len(idx),14),replace=False);X.append(seq(T,c,idx));y+=[CLASSES.index(k)]*len(idx);g+=[v]*len(idx)
X=np.vstack(X);y=np.array(y);g=np.array(g);print('examples',X.shape,np.bincount(y))
def fit(tr,seed=0):
    w=np.ones(len(tr));yt=y[tr];w[yt==0]=(yt>0).sum()/(yt==0).sum()
    return H(max_iter=300,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=3,random_state=seed).fit(X[tr],yt,sample_weight=w)
fold={};M_={}
for k,(a,b) in enumerate(KFold(5,shuffle=True,random_state=1).split(V)):
    M_[k]=fit(np.flatnonzero(np.isin(g,V[a])));fold.update({v:k for v in V[b]})
pickle.dump(dict(models=M_,fold=fold),open('cv.pkl','wb'))
j={n:i for i,n in enumerate(NAMES)}
SC={'fixed 10% limit':lambda F,v:np.abs(np.nanmean(F[:,:4],1)),'own normal, no ML':lambda F,v:np.abs(F[:,j['zB']]),'ML model':lambda F,v:1-M_[fold[v]].predict_proba(F)[:,0]}
def events(s,thr,gap=20):                            # one alarm = 2 trips running over the line, then quiet for 20 trips
    o=(s[1:]>thr)&(s[:-1]>thr);e=[];last=-99
    for i in np.flatnonzero(o):
        if i-last>gap: e.append(i+1)
        last=i if i-last>gap else last
    return e
lg=lambda F,v:(lambda p:np.log((p+1e-6)/(1-p+1e-6)))(1-M_[fold[v]].predict_proba(F)[:,0])
_z={v:np.abs(clean[v][:,j['zB']]) for v in V};_l={v:lg(clean[v],v) for v in V}
SCALE={k:(np.nanquantile(np.concatenate([_z[v] for v in V if fold[v]!=k]),.99),np.nanquantile(np.concatenate([_l[v] for v in V if fold[v]!=k]),.99)) for k in range(5)}
SC['combined']=lambda F,v:np.abs(F[:,j['zB']])/SCALE[fold[v]][0]+np.clip(lg(F,v)/SCALE[fold[v]][1],0,None)
S={m:{v:f(clean[v],v) for v in V} for m,f in SC.items()};trips=sum(len(clean[v]) for v in V)
def rate(m,thr,vs): return 1000*sum(len(events(S[m][v],thr)) for v in vs)/sum(len(S[m][v]) for v in vs)
def pick(m,vs,target):
    a=np.concatenate([S[m][v] for v in vs]);q=np.unique(np.quantile(a[~np.isnan(a)],1-np.geomspace(.5,1e-4,500)))
    for t in q:
        if rate(m,t,vs)<=target and t>q[len(q)//4]: return t
    return q[-1]
test=[]                                              # fresh faults for the exam: every car, every kind and size
rt=np.random.default_rng(99)
for v in V:
    c=C[v];n=len(c['T'])
    for kd,ss in SIZES.items():
        for sz in ss:
            ramp=int(rt.choice([1,15]));hi=n-ramp-12
            if hi<=REF+NOW: continue
            on=int(rt.integers(REF+NOW,hi));T=inject(c['T'],c['M'],kd,sz,on,ramp,rt);idx=range(on-2,min(n,on+ramp+10));test.append((v,kd,sz,on,ramp,seq(T,c,idx)))
# a fault type the model never trained on: weak fuel supply, which only shows when the engine works hard
for v in V:
    c=C[v];n=len(c['T']);hi=n-13
    if hi<=REF+NOW: continue
    on=int(rt.integers(REF+NOW,hi));idle=np.nanmedian(c['M'][:,0]);F0=np.interp(c['M']/idle,[1,3,8,14],[0,3,12,20]);J=rt.normal(1,.15,(n,1));T=c['T'].copy();T[on:]=(np.round((T+np.nan_to_num(F0)*J)/STEP)*STEP)[on:]
    test.append((v,'NEVER TRAINED ON weak fuel supply',0,on,1,seq(T,c,range(on-2,min(n,on+11)))))
print('test faults',len(test));out={}
for target in(4,2,1):
    print(f'\n=== about {target} false alarms per 1,000 trips');out[target]={}
    for m,f in SC.items():
        thr={k:pick(m,[v for v in V if fold[v]!=k],target) for k in range(5)}
        fa=1000*sum(len(events(S[m][v],thr[fold[v]])) for v in V)/trips;R={};cause=[]
        for v,kd,sz,on,ramp,F in test:
            s=f(F,v);hit=[i for i in range(3,len(s)) if s[i]>thr[fold[v]] and s[i-1]>thr[fold[v]]];R.setdefault((kd,sz),[]).append(bool(hit))
            if m=='combined' and hit: q=M_[fold[v]].predict_proba(F[hit[0]:hit[0]+1])[0,1:];q=q/q.sum();cause.append((kd,CLASSES[1+np.argmax(q)],q.max()))
        r={f'{k[0]} {k[1]}':round(100*np.mean(x)) for k,x in R.items()};out[target][m]=dict(false=round(fa,2),**r);print(f'{m:20s} false {fa:4.1f} |',' '.join(f"{k.replace('air ','').replace('sensor reads ','sens ')}:{x}%" for k,x in r.items()))
        if cause:
            for k in list(SIZES)+['NEVER TRAINED ON weak fuel supply']:
                q=[(b==k,c) for a,b,c in cause if a==k];sure=[r for r,c in q if c>=.9];print('     ',k,'| alarms',len(q),'| sure',round(100*len(sure)/len(q)),'% | right when sure',round(100*np.mean(sure)),'% | right overall',round(100*np.mean([r for r,c in q])))
json.dump(out,open('results.json','w'),indent=1)
thr={k:pick('ML model',[v for v in V if fold[v]!=k],1) for k in range(5)}
pickle.dump(dict(S=S,test=test,clean=clean,fold=fold,V=V,SCALE=SCALE),open('eval.pkl','wb'))
for kd in('ICE','HEV'):
    vs=[v for v in V if C[v]['kind']==kd];print(kd,'cars',len(vs),'false per 1000',round(1000*sum(len(events(S['ML model'][v],thr[fold[v]])) for v in vs)/sum(len(clean[v]) for v in vs),2))
bad=[(v,e+REF+NOW-1) for v in V for e in events(S['ML model'][v],thr[fold[v]])];print('unprompted alarms',len(bad),'on',len({v for v,_ in bad}),'cars');json.dump([[int(a),int(b)] for a,b in bad],open('alarms.json','w'))
# final model on every car, threshold from cars each fold had not seen
final=fit(np.arange(len(y)));T_all={t:float(np.median([pick('ML model',[v for v in V if fold[v]!=k],t) for k in range(5)])) for t in(4,2,1)}
pickle.dump(dict(model=final,threshold=T_all,names=NAMES,classes=CLASSES),open('beacon_model.pkl','wb'));print('thresholds',T_all)
import collections
from sklearn.inspection import permutation_importance
b=np.flatnonzero(np.isin(g,[v for v in V if fold[v]==0]));p=permutation_importance(M_[0],X[b],y[b],n_repeats=3,random_state=0,scoring='balanced_accuracy');print('what it relies on',[(NAMES[i],round(p.importances_mean[i],3)) for i in np.argsort(-p.importances_mean)[:9]])
# placebo: jitter with no fault must not raise alarms
pl=np.random.default_rng(5);thr={k:pick('ML model',[v for v in V if fold[v]!=k],2) for k in range(5)};e=0
for v in V:
    T=C[v]['T'];T2=np.round((T+pl.normal(0,.35,T.shape))/STEP)*STEP;e+=len(events(SC['ML model'](seq(T2,C[v],range(REF+NOW-1,len(T))),v),thr[fold[v]]))
print('placebo false alarms per 1000 trips',round(1000*e/trips,2))
