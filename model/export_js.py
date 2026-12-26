"""Writes the trained model and the page's real data for the website: site/model-data.js"""
import sys,os,base64,json,pickle
HERE=os.path.dirname(os.path.abspath(__file__))
import numpy as np;from beacon_model import *;from data import cars
S=os.path.join(HERE,'..','site','');C=cars();d=pickle.load(open(os.path.join(HERE,'beacon_model.pkl'),'rb'));m=d['model'];b64=lambda a:base64.b64encode(a.tobytes()).decode()
# only the three fault classes: the healthy one cancels out when the causes are compared
f,v,l,r,n=[],[],[],[],[]
for rnd in m._predictors:
    for p in rnd[1:]:
        N=p.nodes;n.append(len(N));leaf=N['is_leaf']==1
        f+=np.where(leaf,255,N['feature_idx']|(N['missing_go_to_left'].astype(int)<<6)).tolist();v+=np.where(leaf,N['value'],N['num_threshold']).tolist();l+=N['left'].tolist();r+=N['right'].tolist()
assert max(l+r)<256 and max(n)<256
M=dict(n=b64(np.array(n,np.uint8)),f=b64(np.array(f,np.uint8)),v=b64(np.array(v,'<f8')),l=b64(np.array(l,np.uint8)),r=b64(np.array(r,np.uint8)),base=m._baseline_prediction[0][1:].tolist(),limit=d['limit'])
V=int(sys.argv[1]);i=int(sys.argv[2]);c=C[V];T=c['T'][i-24:i+1];o=c['oat'][i-24:i+1];car=[[None if np.isnan(x) else round(float(x),3) for x in t] for t in T]
A=np.nanmedian(np.where(np.isnan(c['T']),np.nan,c['M']),0);print('car',V,c['kind'],'airflow',A.round(1),'gaps',np.isnan(T).sum())
pre={k:np.round(fault(k,s,A,A[0]),1).tolist() for k,s in(('air leak',4),('air sensor reads low',12),('air sensor reads high',12))};pre['weak']=np.round(np.interp(A/A[0],[1,3,8,14],[0,3,12,20]),1).tolist();print(pre)
# every trip of every car, one byte each, longest history first
order=sorted(C,key=lambda k:-len(C[k]['T']));tr=np.concatenate([np.clip(np.round(np.nanmean(C[k]['T'],1)),-100,100) for k in order]).astype(np.int8);rows=[len(C[k]['T']) for k in order];print(sum(rows),rows[:5],rows[-3:],np.percentile(tr,[1,10,50,90,99]))
open(S+'model-data.js','w').write('// Written by model/export_js.py. The trained model (900 small trees), a real car to try it on, and every real trip used.\nwindow.BEACON_MODEL='+json.dumps(M,separators=(',',':'))+';\nwindow.BEACON_CAR='+json.dumps(dict(id=V,trips=car,temp=[round(float(x),1) for x in o]),separators=(',',':'))+';\nwindow.BEACON_TRIPS='+json.dumps(dict(rows=rows,t=b64(tr)),separators=(',',':'))+';\n')
print(os.path.getsize(S+'model-data.js'),'bytes')
