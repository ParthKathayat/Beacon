"""Beacon early-fault model.
Alarm: a rule. A cab's last 5 trips are compared with its own 20 before them.
Cause: a machine-learning model that reads the pattern across airflow bands, or says "not sure"."""
import numpy as np,warnings
warnings.filterwarnings('ignore')
STEP=.78125; REF,NOW=20,5; CLASSES=['healthy','air leak','air sensor reads low','air sensor reads high']
NAMES=['now_'+b for b in('idle','gentle','normal','hard')]+['dA_'+b for b in('idle','gentle','normal','hard')]+['dB_'+b for b in('idle','gentle','normal','hard')]+['meanA','meanB','zA','zB','slopeA','slopeB','sameA','sameB','spreadA','spreadB','spread_now','trend','temp_change','trips_seen']
def med(a): return np.nanmedian(a,0) if len(a) else np.full(a.shape[1],np.nan)
def features(T,oat,i,okA=None):
    """T: trips x 4 table of total fuel trim (%), one column per airflow band. Uses trips up to and including i."""
    now=T[i-NOW+1:i+1];A=T[:REF];B=T[max(0,i-NOW-REF+1):i-NOW+1]
    n,a,b=med(now),med(A),med(B);dA,dB=n-a,n-b
    row=lambda W,r:np.nanmean(W-r,1)
    sA=1+1.4826*np.nanmedian(np.abs(row(A,a)));sB=1+1.4826*np.nanmedian(np.abs(row(B,b)))
    rA,rB=row(now,a),row(now,b);mA,mB=np.nanmean(dA),np.nanmean(dB)
    lo=lambda d:np.nanmean(d[:2])-np.nanmean(d[2:])
    half=row(T[max(0,i-9):i-4],b)
    return np.r_[n,dA,dB,mA,mB,mA/sA,mB/sB,lo(dA),lo(dB),np.nanmean(np.sign(rA)==np.sign(mA)),np.nanmean(np.sign(rB)==np.sign(mB)),sA,sB,np.nanstd(row(now,n)),np.nanmedian(rB)-np.nanmedian(half) if len(half) else np.nan,np.nanmedian(oat[i-NOW+1:i+1])-np.nanmedian(oat[max(0,i-NOW-REF+1):i-NOW+1]),i]
# ---- faults measured on the Linkoping test engine (LiU-ICE): extra fuel (%) against airflow relative to idle
XF=np.array([1.,1.2,2.,3.4,5.6,9.,17.]); LEAK=(np.array([25.9,22.2,14.7,15.1,10.6,6.,2.9])+np.array([28.4,21.3,23.6,38.6,23.4,12.3,6.])/1.75)/2
def fault(kind,size,M,idle):
    """size: leak = hole diameter in mm; sensor = percent it misreads."""
    if kind=='air leak': return np.interp(np.log(np.clip(M/idle,1,17)),np.log(XF),LEAK)*(size/4)**2*(1.0 if size<=4 else (1.75/2.25))
    return np.full_like(M,100*(1/(1-size/100)-1) if kind.endswith('low') else 100*(1/(1+size/100)-1))
def inject(T,M,kind,size,on,ramp,rng):
    idle=np.nanmedian(M[:,0]);F=fault(kind,size,np.where(np.isnan(M),idle,M),idle)
    g=np.clip((np.arange(len(T))-on+1)/ramp,0,1)[:,None];J=rng.normal(1,.15,(len(T),1))*rng.normal(1,.08,T.shape)
    return np.clip(np.round((T+F*g*J)/STEP)*STEP,-45,55)

def shift(T,i,ref=None):
    """How far the last 5 trips sit from this cab's own normal: (score, change per band, usual, now)."""
    now=T[i-NOW+1:i+1];B=T[max(0,i-NOW-REF+1):i-NOW+1] if ref is None else ref
    n,b=med(now),med(B);d=n-b;m=np.nanmean(d);s=1+1.4826*np.nanmedian(np.abs(np.nanmean(B-b,1)));u,w=np.nanmean(b),np.nanmean(n)
    return (0. if np.isnan(m) or abs(w)<abs(u) or abs(w)<2.5 else abs(m)/s),d,u,w
def cause(model,T,oat,i,at=None):
    """at: trip where the alarm was raised. Its 'usual' is kept, so the cab can't get used to the fault."""
    if at is not None and i>at: T=np.vstack([T[:at-NOW+1],T[i-NOW+1:i+1]]);oat=np.r_[oat[:at-NOW+1],oat[i-NOW+1:i+1]];i=len(T)-1
    F=features(T,oat,i);p=model.predict_proba(F[None])[0][1:];return p/p.sum(),F[8:12]
def name(seen):
    """seen: list of (probabilities, change per band), one for each trip since the alert. Averages them so one odd trip can't change the answer."""
    q=np.mean([a for a,_ in seen],0);d=np.nanmean([b for _,b in seen],0);m=np.nanmean(d);up=np.nanmean(d[2:])-np.nanmean(d[:2])
    return 'not sure' if q.max()<.65 or (m>0 and up>.35*m) else CLASSES[1+int(q.argmax())]

class Cab:
    """One cab. Call add(trip, temperature) after every trip; call repaired() when a garage fixes something."""
    def __init__(self,model,limit): self.m,self.limit=model,limit;self.repaired()
    def repaired(self): self.T=np.empty((0,4));self.oat=np.empty(0);self.at=None;self.last=0.;self.seen=[]
    def add(self,trip,oat=np.nan):
        """trip: total fuel trim (%) at idle, gentle, normal and hard airflow. Use nan where there were no readings."""
        self.T=np.vstack([self.T,np.asarray(trip,float)]);self.oat=np.r_[self.oat,oat];i=len(self.T)-1
        if i<REF+NOW-1: return dict(status='learning',trips_left=REF+NOW-1-i)
        if self.at is None:
            s,d,u,w=shift(self.T,i);hot=s>self.limit;fire=hot and self.last>self.limit;self.last=s
            if not fire: return dict(status='healthy',usual=round(float(u),1),now=round(float(w),1),score=round(float(s),2))
            self.at=i;self.seen=[];self.ref=self.T[i-NOW-REF+1:i-NOW+1].copy()
        s,d,u,w=shift(self.T,i,self.ref)
        if i-self.at>=NOW and abs(np.nanmean(d))<1.5: self.at=None;self.last=0.;return dict(status='recovered',usual=round(float(u),1),now=round(float(w),1))
        self.seen.append(cause(self.m,self.T,self.oat,i,self.at))
        return dict(status='alert',since_trip=self.at+1,cause=name(self.seen),usual=round(float(u),1),now=round(float(w),1),change=[None if np.isnan(x) else round(float(x),1) for x in d])
def load(path=None):
    """Returns a function that makes a new Cab. Only open a .pkl file you trust."""
    import os,pickle;d=pickle.load(open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)),'beacon_model.pkl'),'rb'));return lambda:Cab(d['model'],d['limit'])

def battery(volts,drop=.5):
    """Charging check, a plain rule. volts: the high-end (90th percentile) running voltage of each trip. True when 3 trips in a row sit well below this cab's first 10."""
    v=np.asarray(volts,float);return len(v)>=13 and bool(np.nanmax(v[-3:])<np.nanmedian(v[:10])-drop)
