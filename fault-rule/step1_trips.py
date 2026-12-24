"""Beacon fault model, version 0.
Data: Vehicle Energy Dataset, https://github.com/gsoh/VED (unzip both .7z files into ./ved_x)
Run step 1:  python step1_trips.py ved_x     Run step 2:  python step2_flags.py
Rule: a car is flagged when the 10-trip rolling median of long-term fuel trim (bank 1) goes beyond +/-10 percent.
"""
import pandas as pd,glob,sys,re
from concurrent.futures import ProcessPoolExecutor
b=sys.argv[1]
def rd(f):
    d=pd.read_csv(f,low_memory=False);d.columns=[re.sub(r'\[.*','',c).strip() for c in d.columns]
    lt=[c for c in d if c.startswith('Long Term Fuel Trim')];st=[c for c in d if c.startswith('Short Term Fuel Trim')]
    k=['DayNum','VehId','Trip','Vehicle Speed','MAF','Engine RPM']+lt+st
    d=d[k]
    for c in k: d[c]=pd.to_numeric(d[c],errors='coerce')
    g=d.groupby(['VehId','Trip'])
    r=g.agg(day=('DayNum','first'),n=('DayNum','size'));
    for c in lt+st: r[c]=g[c].median(); r[c+'_n']=g[c].count()
    return r.reset_index(),len(d)
if __name__=='__main__':
    fs=sorted(glob.glob(b+'/**/*.csv',recursive=True))
    with ProcessPoolExecutor(2) as ex: o=list(ex.map(rd,fs))
    t=pd.concat([x[0] for x in o]);t.to_pickle('work/trips.pkl')
    print('rows',sum(x[1] for x in o),'trips',len(t),'veh',t.VehId.nunique());print(t.columns.tolist());print(t.describe().T.iloc[:, [0,1,3,4,5,6,7]])
