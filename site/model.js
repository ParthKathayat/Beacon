// The trained model, running in the browser. A copy of model/beacon_model.py: same sums, same trees, same answers.
const Beacon=(()=>{
const STEP=.78125,ok=x=>x!==null&&!Number.isNaN(x),num=a=>a.filter(ok),mean=a=>{a=num(a);return a.length?a.reduce((x,y)=>x+y,0)/a.length:NaN;},median=a=>{a=num(a).sort((x,y)=>x-y);const n=a.length;return n?n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2:NaN;};
const cols=R=>[0,1,2,3].map(j=>median(R.map(r=>r[j]))),less=(r,q)=>r.map((x,j)=>ok(x)?x-q[j]:NaN),spread=(R,q)=>1+1.4826*median(R.map(r=>Math.abs(mean(less(r,q)))));
let M=null;
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function load(m){const v=bytes(m.v);M={n:bytes(m.n),f:bytes(m.f),l:bytes(m.l),r:bytes(m.r),v:new Float64Array(v.buffer),base:m.base,limit:m.limit};}
// 25 trips in, oldest first: 20 to learn from, then the 5 being judged
function look(T,temp){
  const now=T.slice(20),old=T.slice(0,20),n=cols(now),b=cols(old),d=less(n,b),m=mean(d),s=spread(old,b),slope=mean(d.slice(0,2))-mean(d.slice(2)),rows=now.map(r=>mean(less(r,b))),half=T.slice(15,20).map(r=>mean(less(r,b))),
    same=mean(rows.map(x=>Math.sign(x)===Math.sign(m)?1:0)),nr=num(now.map(r=>mean(less(r,n)))),mu=mean(nr),sd=Math.sqrt(mean(nr.map(x=>(x-mu)**2)));
  const usual=mean(b),is=mean(n);
  return{d,usual,now:is,score:Number.isNaN(m)||Math.abs(is)<Math.abs(usual)||Math.abs(is)<2.5?0:Math.abs(m)/s,F:[...n,...d,...d,m,m,m/s,m/s,slope,slope,same,same,s,s,sd,median(rows)-median(half),median(temp.slice(20))-median(temp.slice(0,20)),24]};
}
function cause(F){const z=[...M.base];let at=0;for(let t=0;t<M.n.length;t++){let k=0;for(;;){const i=at+k,f=M.f[i];if(f===255){z[t%3]+=M.v[i];break;}const x=F[f&63];k=(Number.isNaN(x)?f>>6:x<=M.v[i])?M.l[i]:M.r[i];}at+=M.n[t];}const top=Math.max(...z),e=z.map(x=>Math.exp(x-top)),s=e.reduce((a,b)=>a+b);return e.map(x=>x/s);}
const NAMES=['leak','low','high'];
function judge(T,temp){const L=look(T,temp),q=cause(L.F),m=mean(L.d),up=mean(L.d.slice(2))-mean(L.d.slice(0,2)),top=Math.max(...q),rising=m>0&&up>.35*m;return{...L,q,alert:L.score>M.limit,limit:M.limit,rising,cause:top<.65||rising?'unsure':NAMES[q.indexOf(top)]};}
return{load,judge,STEP,get ready(){return!!M;}};
})();

// The demo on the website: four bars you can drag, and the picture story of how the model was made.
{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const box=$('#md-bars'),chips=$('#md-k'),LO=-20,HI=40,Y=v=>(HI-v)/(HI-LO)*100,BANDS=['Idling','Gentle','Normal driving','Working hard'];
const SHAPES={leak:['Air leak',[21,17,12,6]],low:['Air sensor reads low',[14,14,14,14]],high:['Air sensor reads high',[-11,-11,-11,-11]],weak:['Weak fuel pump',[0,3,8,14]],none:['Nothing wrong',[0,0,0,0]]};
const WORDS={leak:['Air leak.','The extra fuel is highest at idle and fades as the engine works harder. That’s what a hole does: it matters most when the engine is breathing the least.'],low:['Air sensor reads low.','The engine adds about the same extra fuel at every speed. A hole wouldn’t do that. A sensor that under-counts the air would.'],high:['Air sensor reads high.','The engine is cutting fuel. A sensor that over-counts the air makes it do that.']};
let b=[...SHAPES.leak[1]],pick='leak',car=null,last=null;
box.innerHTML='<i class="md-ok"></i><i class="md-0"></i>'+BANDS.map((n,i)=>`<div class="md-c" data-i="${i}"><b></b><u></u><input type="range" min="${LO}" max="${HI}" step="1" aria-label="Extra fuel: ${n}"></div>`).join('');
$('#md-x').innerHTML=BANDS.map(n=>`<span>${n}</span>`).join('');
const sign=v=>(v>0?'+':v<0?'−':'')+Math.abs(v)+'%',one=v=>Math.abs(v).toFixed(1)+'%';
function paint(){
  chips.innerHTML=Object.entries(SHAPES).map(([k,[n]])=>`<button data-k="${k}" aria-pressed="${k===pick}">${n}</button>`).join('');
  $$('.md-c',box).forEach((c,i)=>{const v=b[i],top=Math.min(Y(v),Y(0)),h=Math.abs(Y(v)-Y(0));c.style.setProperty('--t',top+'%');c.style.setProperty('--h',h+'%');c.classList.toggle('neg',v<0);$('b',c).textContent=sign(v);const r=$('input',c);r.value=v;r.setAttribute('aria-valuetext',sign(v));});
  if(!car)return;
  const T=car.trips.map((r,i)=>i<20?r:r.map((x,j)=>x===null?null:Math.round((x+b[j])/Beacon.STEP)*Beacon.STEP)),R=last=Beacon.judge(T,car.temp),un=R.cause==='unsure';
  $('#md-n').textContent=R.alert?`No. The engine is ${R.now<0?'cutting':'adding'} ${one(R.now)} ${R.now<0?'of its':'extra'} fuel. It usually adds ${one(R.usual)}.`:'Yes. It’s inside this car’s usual range, so there’s no alert.';
  $('#md-v').textContent=!R.alert?'Nothing to report.':un?'Not sure.':WORDS[R.cause][0];
  $('#md-w').textContent=!R.alert?'The model is only asked for a cause after the rule raises an alert.':!un?WORDS[R.cause][1]:R.rising?'Left alone, it would blame the closest fault it knows. But the extra fuel grows as the engine works harder, and it was never taught a fault that does that. Our safety check stops the guess and asks the garage to look.':'The shape sits between two faults, so it asks the garage to look instead of guessing.';
  $('#model').dataset.st=!R.alert?'ok':un?'un':'al';
  $('#md-q').innerHTML=['leak','low','high'].map((k,i)=>`<li class="${R.alert&&k===R.cause?'on':''}"><span>${SHAPES[k][0]}</span><i style="--v:${R.alert?R.q[i]:0}"></i><b>${R.alert?Math.round(R.q[i]*100)+'%':''}</b></li>`).join('');
  tree(R);
}
const set=(i,v)=>{b[i]=Math.max(LO,Math.min(HI,Math.round(v)));pick='';paint();};
const drag=e=>{const c=e.currentTarget,r=box.getBoundingClientRect();set(+c.dataset.i,HI-(e.clientY-r.top)/r.height*(HI-LO));};
$$('.md-c',box).forEach(c=>{c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);$('input',c).focus({preventScroll:true});drag(e);e.preventDefault();};c.onpointermove=e=>{if(c.hasPointerCapture(e.pointerId))drag(e);};$('input',c).oninput=e=>set(+c.dataset.i,+e.target.value);});
chips.onclick=e=>{const t=e.target.closest('button');if(!t)return;pick=t.dataset.k;b=[...SHAPES[pick][1]];paint();$(`[data-k="${pick}"]`,chips).focus({preventScroll:true});};

/* the first tree the model grew for air leaks, with the visitor's car running through it */
function tree(R){const s=R.F[16],a=[s>3.467,R.F[14]>.9417,s>4.736],go=[a[0],a[0]&&a[1],a[0]&&a[1]&&a[2]];
  const q=(on,t,yes)=>`<li class="${on?'on':''}"><p>${t}</p><b>${on?(yes?'Yes':'No'):''}</b></li>`;
  $('#mk-tree').innerHTML=q(1,'Is the extra fuel at low speeds at least 3.5 points above the extra fuel at high speeds?',a[0])+q(go[0],'Has the car moved away from its usual readings?',a[1])+q(go[1],'Is that gap at least 4.7 points?',a[2])+`<li class="end ${go[1]?'on':''}"><p>${!a[0]?'It moves to other questions.':!a[1]?'It barely votes either way.':a[2]?'It gives a strong vote for an air leak.':'It gives a vote for an air leak.'}</p></li>`;}

/* every trip of every car */
function map(){const c=$('#mk-map'),D=window.BEACON_TRIPS;if(!c||!D)return;const t=new Int8Array(Uint8Array.from(atob(D.t),x=>x.charCodeAt(0)).buffer),n=D.rows.length,W=D.rows[0],P=4;c.width=W*P;c.height=n*P;const x=c.getContext('2d');let k=0;D.rows.forEach((m,y)=>{for(let i=0;i<m;i++){const v=Math.min(1,Math.abs(t[k++])/22);x.fillStyle=v<.62?`rgb(${46+v/.62*209},${45+v/.62*153},${43-v/.62*33})`:`rgb(255,${198-(v-.62)/.38*100},${10+(v-.62)/.38*30})`;x.fillRect(i*P,y*P,P-1,P-1);}});}

/* what the test engine showed: extra fuel against how hard it breathes */
{const X=[1,1.2,2,3.4,5.6,9,17],L=[25.9,22.2,14.7,15.1,10.6,6,2.9],w=640,h=300,x=v=>16+Math.log(v)/Math.log(17)*(w-32),y=v=>h-34-(v+16)*(h-60)/46,line=L.map((v,i)=>(i?'L':'M')+x(X[i]).toFixed(1)+' '+y(v).toFixed(1)).join('');
$('#mk-eng').innerHTML=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Extra fuel on the test engine. A leak adds 26% at idle and 3% when working hard. A wrong sensor changes it by the same amount everywhere."><path d="M16 ${y(0)}H${w-16}" class="z"/><path d="M16 ${y(18)}H${w-16}" class="s"/><path d="M16 ${y(-11)}H${w-16}" class="s"/><path d="${line}" class="l"/>${L.map((v,i)=>`<circle cx="${x(X[i])}" cy="${y(v)}" r="7"/>`).join('')}<text x="44" y="${y(25.9)+2}" class="y">4 mm hole: 26% extra</text><text x="${w-16}" y="${y(18)-10}" text-anchor="end">Sensor 15% low</text><text x="${w-16}" y="${y(-11)-10}" text-anchor="end">Sensor 15% high</text><text x="16" y="${h-6}" class="m">Idling</text><text x="${w-16}" y="${h-6}" text-anchor="end" class="m">Working hard</text></svg>`;}
$('#mk-ex').innerHTML=[['Healthy',11934,'p'],['Air leak',5402,'y'],['Air sensor reads low',5470,'g'],['Air sensor reads high',5537,'r']].map(([n,v,c])=>`<li class="${c}" style="--v:${v}"><b>${v.toLocaleString('en-IN')}</b><span>${n}</span></li>`).join('');
$('#mk-cv').innerHTML=Array.from({length:5},(_,r)=>`<div>${Array.from({length:5},(_,c)=>`<i class="${r===c?'on':''}"></i>`).join('')}</div>`).join('');

paint();
// the model and the trip data are 400 KB, so they load only when someone gets close to this section
new IntersectionObserver((E,o)=>{if(!E.some(e=>e.isIntersecting))return;o.disconnect();const s=document.createElement('script');s.src='model-data.js';s.onload=()=>{Beacon.load(window.BEACON_MODEL);car=window.BEACON_CAR;$('#model').classList.add('ready');paint();map();};s.onerror=()=>{$('#md-v').textContent='The model didn’t load.';$('#md-w').textContent='Check your connection and refresh the page.';};document.head.append(s);},{rootMargin:'1400px 0px'}).observe($('#model'));
}
