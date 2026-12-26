"""Run this first: python3 demo.py. It plays back a real car (VED car 478) trip by trip and prints every change."""
import os,pandas as pd
from beacon_model import load
d=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'car478.csv'));cab=load()();last=None
for i,r in enumerate(d.itertuples(),1):
    o=cab.add([r.idle,r.gentle,r.normal,r.hard],r.outside_temp);k=(o['status'],o.get('cause'))
    if k!=last:
        t=f"trip {i:3d}, day {r.day:3.0f}: {o['status']}"
        if 'now' in o: t+=f", usual {o['usual']}%, now {o['now']}%"
        if 'cause' in o: t+=f", likely cause: {o['cause']}"
        print(t);last=k
