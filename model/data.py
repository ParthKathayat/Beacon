"""Step 2. Keep the cars with enough good trips. Set VED_STATIC to the spreadsheet of car types that comes with VED."""
import os,pandas as pd,numpy as np
def cars():
    t=pd.read_pickle('trips.pkl');s=pd.read_excel(os.environ.get('VED_STATIC','VED_Static_Data_ICE&HEV.xlsx'));s.columns=[c.strip() for c in s.columns]
    ty=[c for c in s if 'Type' in c][0];vid=[c for c in s if 'VehId' in c][0];kind=dict(zip(s[vid],s[ty]))
    N=t[[f'n{i}' for i in range(4)]].fillna(0).values;T=t[[f'tot{i}' for i in range(4)]].values.copy();M=t[[f'maf{i}' for i in range(4)]].values.copy()
    T[N<15]=np.nan;M[N<15]=np.nan;ok=(np.nansum(N*(N>=15),1)>=60)&((~np.isnan(T)).sum(1)>=2)&(~np.isnan(T[:,:2]).all(1))
    t,T,M=t[ok],T[ok],M[ok];O={}
    for v in t.v.unique():
        k=(t.v==v).values
        if k.sum()<40 or len(np.unique(T[k][~np.isnan(T[k])]))<6 or np.isnan(np.nanmedian(M[k][:,0])): continue
        O[int(v)]=dict(T=T[k],M=M[k],oat=t.oat.values[k],day=t.day.values[k],kind=kind.get(v,'?'))
    return O
if __name__=='__main__':
    C=cars();import collections;print(len(C),'cars',sum(len(c['T']) for c in C.values()),'trips',collections.Counter(c['kind'] for c in C.values()))
    span=[c['day'].max()-c['day'].min() for c in C.values()];print('car-days',round(sum(span)),'median span',np.median(span))
