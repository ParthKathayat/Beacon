"""Step 1. Turn raw second-by-second readings into one row per trip, split by how much air the engine was using."""
import pandas as pd,numpy as np,glob,sys,re
from concurrent.futures import ProcessPoolExecutor
EDGE=[0,6,12,22,400]   # grams of air per second: idle, gentle, normal, hard
def rd(f):
    h=pd.read_csv(f,nrows=0).columns;m={re.sub(r'\[.*','',c).strip():c for c in h}
    lt=[c for k,c in m.items() if k=='Long Term Fuel Trim Bank 1'];st=[c for k,c in m.items() if k=='Short Term Fuel Trim Bank 1']
    use={m['DayNum']:'day',m['VehId']:'v',m['Trip']:'trip',m['Timestamp(ms)'] if 'Timestamp(ms)' in m else 'Timestamp(ms)':'ms',m['Vehicle Speed']:'sp',m['MAF']:'maf',m['Engine RPM']:'rpm',m['OAT']:'oat',lt[0]:'lt',st[0]:'st'}
    d=pd.read_csv(f,usecols=list(use),low_memory=False).rename(columns=use)
    for c in d: d[c]=pd.to_numeric(d[c],errors='coerce')
    d['oat']=d.groupby(['v','trip']).oat.transform('median')
    a=d.groupby(['v','trip']).agg(day=('day','first'),mins=('ms',lambda x:(x.max()-x.min())/6e4),oat=('oat','first'),sp=('sp','mean')).reset_index()
    d=d[(d.rpm>400)&d['lt'].between(-50,50)&d.st.between(-50,50)&(d.maf>.5)&(d.ms>60000)]
    d['b']=np.digitize(d.maf,EDGE)-1;d['tt']=d['lt']+d.st
    g=d.groupby(['v','trip','b']).agg(n=('tt','size'),tot=('tt','median'),ltm=('lt','median'),maf=('maf','median')).unstack('b')
    g.columns=[f'{x}{int(y)}' for x,y in g.columns];return a.merge(g.reset_index(),on=['v','trip'])
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e: o=pd.concat(e.map(rd,sorted(glob.glob(sys.argv[1]+'/*.csv'))))
    o.sort_values(['v','day','trip']).to_pickle('trips.pkl');print(len(o),'trips',o.v.nunique(),'cars');print(o.describe().loc[['count','min','50%','max']].T.round(2).to_string())
