import pandas as pd,numpy as np
t=pd.read_pickle('work/trips.pkl')
s=pd.read_excel('ved/Data/VED_Static_Data_ICE&HEV.xlsx');s.columns=[c.strip() for c in s.columns];print(s.columns.tolist())
s=s.rename(columns={'Vehicle Type':'ty'});ice=set(s[s.ty=='ICE'].VehId)
L,S='Long Term Fuel Trim Bank 1','Short Term Fuel Trim Bank 1'
d=t[t.VehId.isin(ice)&(t[L+'_n']>=60)].sort_values(['VehId','day']).copy()
d=d[d.groupby('VehId').Trip.transform('size')>=30]
# drop cars whose channel never moves (not reporting)
d=d[d.groupby('VehId')[L].transform('nunique')>=3]
print('petrol cars usable',d.VehId.nunique(),'trips',len(d),'rows',int(d.n.sum()))
d['r']=d.groupby('VehId')[L].transform(lambda x:x.rolling(10,min_periods=10).median())
m=d.groupby('VehId').r.agg(lambda x:x.abs().max())
for th in (5,8,10,15,20,25): print(th,(m>th).sum(),round((m>th).mean()*100,1))
print('overall median abs',d.groupby('VehId')[L].median().abs().gt(10).sum())
# persistent: share of trips outside 10
p=d.assign(o=d[L].abs()>10).groupby('VehId').o.mean();print('cars >25% trips out',(p>.25).sum(),' >50%',(p>.5).sum())
# drifters
out=[]
for v,g in d.groupby('VehId'):
    g=g.reset_index(drop=True);b=g[L][:20].median();x=g.r
    if abs(b)>5: continue
    c=np.where(x.abs()>10)[0];c=c[c>=20]
    if len(c)==0: continue
    dv=(g[L]-b).rolling(5,min_periods=5).median().abs()
    w=np.where(dv>5)[0];w=w[w>=20]
    out.append((v,round(b,1),round(x.abs().max(),1),len(g),g.day[c[0]]-(g.day[w[0]] if len(w) else np.nan),c[0]-(w[0] if len(w) else np.nan),g.day[c[0]]))
o=pd.DataFrame(out,columns=['veh','base','max','trips','lead_days','lead_trips','day']);print(o.to_string());print(o.lead_days.median(),o.lead_trips.median(),len(o))
# false early alerts: normal-baseline cars alerting but never crossing
nb=al=0
for v,g in d.groupby('VehId'):
    g=g.reset_index(drop=True);b=g[L][:20].median()
    if abs(b)>5 or g.r.abs()[20:].max()>10: continue
    nb+=1;dv=(g[L]-b).rolling(5,min_periods=5).median().abs();al+=(dv[20:]>5).any()
print('stable cars',nb,'alerted',al)
d.to_pickle('work/d.pkl')
