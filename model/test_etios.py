"""Check on a healthy Toyota Etios (carOBD, a different car, country and logger). It has no airflow meter, so airflow is worked out from manifold pressure and engine speed."""
import glob,sys,os,numpy as np,pandas as pd
from beacon_model import *
EDGE=[0,6,12,22,400];root=sys.argv[1];rows=[]
fs=sorted(glob.glob(root+'/**/*.csv',recursive=True))
for f in fs:
    d=pd.read_csv(f,index_col=False,skipinitialspace=True);d.columns=[c.split(' (')[0].strip() for c in d.columns]
    if 'LONG_TERM_FUEL_TRIM_BANK_1' not in d: continue
    d=d.apply(pd.to_numeric,errors='coerce');r=d.ENGINE_RPM;p=d.INTAKE_MANIFOLD_PRESSURE;t=d.INTAKE_AIR_TEMP
    air=r/120*1.5*.85*p/101.3*1.184*298/(t+273);tt=d.LONG_TERM_FUEL_TRIM_BANK_1+d.SHORT_TERM_FUEL_TRIM_BANK_1
    ok=(r>400)&(d.COOLANT_TEMPERATURE>70)&tt.between(-50,50);b=np.digitize(air,EDGE)-1
    q=[tt[ok&(b==k)].median() if (ok&(b==k)).sum()>=15 else np.nan for k in range(4)]
    if ok.sum()>=60 and np.isfinite(q).sum()>=2: rows.append((os.path.basename(f),q,t.median()))
print(len(fs),'files',len(rows),'usable trips');T=np.array([r[1] for r in rows]);print('median trim per band',np.nanmedian(T,0),'coverage',np.isfinite(T).mean(0).round(2))
new=load();cab=new();st=[cab.add(q,o) for _,q,o in rows]
print('alerts',[(i+1,s) for i,s in enumerate(st) if s['status']!='healthy' and s['status']!='learning'][:3]);print('max score',max(s.get('score',0) for s in st),'limit',cab.limit)
M=np.tile([3.5,9,16,30],(len(T),1)).astype(float);rng=np.random.default_rng(3)
for kd,s in(('air leak',3),('air leak',4),('air sensor reads low',10),('air sensor reads high',10)):
    n=0;h=0;c=[]
    for on in range(30,len(T)-14,4):
        X=inject(T,M,kd,s,on,1,rng);k=new();n+=1;o=None
        for i in range(on+10):
            o=k.add(X[i],rows[i][2])
            if o['status']=='alert' and i<on: break
        if o['status']=='alert' : h+=1;c.append(o['cause'])
    import collections;print(kd,s,f'{h}/{n}',dict(collections.Counter(c)))
