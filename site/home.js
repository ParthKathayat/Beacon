// The website: hero slider, 52 trips, the chat, the plates, the test results and the price.
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion: reduce)');
// one 3D car for the whole site. Pages ask for it here; pictures stand in until it has loaded, or if it can't.
let stageNow=null;
function stage(el,o){stageNow={el,o};if(window.Car)window.Car.mount(el,o);}
function carSet(o){if(stageNow)Object.assign(stageNow.o,o);window.Car?.set(o);}
addEventListener('car:module',()=>{if(stageNow)window.Car.mount(stageNow.el,stageNow.o);});

// the driver's screen: st is ok, warn or stop. Text must already be safe HTML.
const driverScreen=(st,head,line,band)=>`<div class="ds-s ds-${st}"><small>Vehicle status</small><b>${head}</b><p>${line}</p><i>${band}</i></div>`;

{
/* the header stays on screen, with a thin line under it once the page has moved */
{const n=$('.nav'),f=()=>n.classList.toggle('stuck',scrollY>8);addEventListener('scroll',f,{passive:true});f();}

/* hero */
const hero=$('.hero'),pull=$('#pull'),lab=$('#pull-l');
let k=0,auto=0;
function setPull(v,live){k=v;pull.value=v*100;const open=v>.5;hero.dataset.open=open?1:0;hero.style.setProperty('--k',v);pull.style.setProperty('--f',v*100+'%');lab.textContent=open?'Push it back together':'Pull the cab apart';pull.setAttribute('aria-valuetext',v<.05?'Whole':v>.95?'In pieces':Math.round(v*100)+' percent apart');$('#h-shut').setAttribute('aria-hidden',open);$('#h-open').setAttribute('aria-hidden',!open);carSet({k:v,live,faults:v>.3?['hose']:[]});}
pull.oninput=()=>{cancelAnimationFrame(auto);setPull(pull.value/100,true);};
lab.onclick=e=>{e.preventDefault();const to=k>.5?0:1,from=k,t0=performance.now();cancelAnimationFrame(auto);if(calm.matches)return setPull(to);const go=t=>{const p=Math.min(1,(t-t0)/1100),e=1-Math.pow(1-p,4);setPull(from+(to-from)*e,true);if(p<1)auto=requestAnimationFrame(go);};auto=requestAnimationFrame(go);};
const HERO={taxi:'RJ 15 AB 1234',small:'DL 1Z C 7306',suv:'DL 3C AB 5678',luxury:'HR 38 X 9054'};let shape='taxi';
const marks=()=>$$('.cars button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.car===shape));
$$('.cars button').forEach(b=>{b.onpointerenter=b.onfocus=()=>window.Car?.fetch(b.dataset.car);b.onclick=()=>{shape=b.dataset.car;marks();carSet({model:shape,plate:HERO[shape]});};});
addEventListener('car:model',()=>{if(stageNow?.el.id==='hero-car'&&window.Car.model!==shape){shape=window.Car.model;marks();}});
window.heroCar=()=>{stage($('#hero-car'),{view:'hero',model:shape,k,g:0,faults:k>.3?['hose']:[],plate:HERO[shape],sel:'',run:0,drag:innerWidth>820});};
setPull(0);

/* one real car's trips: the taxi is the slider */
const typ=TYP,N=TRIPS.length;
const box=$('#trace'),svg=$('svg',box),range=$('#trip'),side=$('#side'),flag=$('#flag'),play=$('#play'),say=$('#trip-say');
let trip=ALERT,timer=0;
function draw(){
  const w=svg.clientWidth,h=svg.clientHeight;if(!w)return;const sm=w<700,X=i=>20+i*(w-40)/(N-1),Y=v=>h-14-(v-4)*(h-40)/32,p=(a,o)=>a.map((v,i)=>(i?'L':'M')+X(i+o).toFixed(1)+' '+Y(v).toFixed(1)).join('');
  let g=`<rect x="0" y="${Y(OWN_HI)}" width="${w}" height="${Y(OWN_LO)-Y(OWN_HI)}" rx="6" fill="#fff" opacity=".5"/><text x="${w-14}" y="${Y(OWN_LO)-12}" text-anchor="end">${tr('Normal for this car')}</text>`;
  TRIPS.forEach((v,i)=>g+=`<circle cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="${sm?2:4}" opacity="${i<trip?.42:.13}"/>`);
  g+=`<path d="${p(typ.slice(trip-1),trip-1)}" fill="none" stroke="#151515" stroke-width="${sm?5:9}" stroke-linejoin="round" stroke-linecap="round" opacity=".16"/><path d="${p(typ.slice(0,trip),0)}" fill="none" stroke="#151515" stroke-width="${sm?5:9}" stroke-linejoin="round" stroke-linecap="round"/>`;
  const x=X(trip-1),y=Y(typ[trip-1]);g+=`<path d="M${x} ${trip>=ALERT?46:y}V${h+60}" stroke="#151515" stroke-width="2.5"/><circle cx="${x}" cy="${y}" r="${sm?8:12}" fill="#ffc60a" stroke="#151515" stroke-width="${sm?4:7}"/>`;
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.innerHTML=g;
  flag.textContent=trip<ALERT?'':tr(trip===ALERT?`Trip ${trip}. Beacon sends the alert.`:DAYS[trip-1]-DAYS[ALERT-1]<1?`Trip ${trip}. Alert sent today.`:`Trip ${trip}. Alert sent ${DAYS[trip-1]-DAYS[ALERT-1]} days ago.`);flag.hidden=trip<ALERT;const fw=flag.offsetWidth;flag.style.left=Math.max(0,Math.min(w-fw,x-fw/2))+'px';
  const cw=side.offsetWidth;side.style.left=Math.max(-cw*.08,Math.min(w-cw*.92,x-cw/2))+'px';
}
function setTrip(n){trip=Math.max(1,Math.min(N,n));range.value=trip;range.style.setProperty('--f',(trip-1)/(N-1)*100+'%');range.setAttribute('aria-valuetext',`Trip ${trip}, ${typ[trip-1].toFixed(1)} percent`);
  say.textContent=trip<LEARN?`Learning this car. ${LEARN-trip} trips to go.`:trip<ALERT-3?'Moving around inside its own normal. Nothing to say.':trip<ALERT?'Climbing. Beacon waits to see if it lasts.':trip===ALERT?`It usually adds 9.3% extra fuel. Now it’s ${typ[trip-1].toFixed(1)}%.`:trip<N?`Adding ${typ[trip-1].toFixed(1)}% extra fuel now.`:'Six months after the alert, it still hasn’t settled back.';draw();}
const stop=()=>{clearInterval(timer);timer=0;play.textContent='Play the trips';};
play.onclick=()=>{if(timer)return stop();if(trip>=N)setTrip(1);play.textContent='Pause';timer=setInterval(()=>{if(trip>=N)return stop();setTrip(trip+1);},130);};
range.oninput=()=>{stop();setTrip(+range.value);};
const slide=e=>{const r=box.getBoundingClientRect();stop();setTrip(Math.round((e.clientX-r.left-20)/((r.width-40)/(N-1)))+1);};
box.onpointerdown=e=>{box.setPointerCapture(e.pointerId);slide(e);};box.onpointermove=e=>{if(box.hasPointerCapture(e.pointerId))slide(e);};
const roTrip=new ResizeObserver(draw);roTrip.observe(svg);side.complete||side.addEventListener('load',draw);document.fonts?.ready.then(draw);setTrip(ALERT);addEventListener('beacon:lang',()=>setTrip(trip));

/* chat */
const thread=$('#thread'),rep=$('#replies');
const add=(t,me)=>{const li=document.createElement('li');if(me)li.className='me';li.textContent=t;thread.append(li);thread.scrollTop=1e5;};
const ask=o=>{rep.innerHTML='';for(const[t,f]of o){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{add(t,1);rep.innerHTML='';setTimeout(()=>{f();rep.querySelector('button')?.focus({preventScroll:true});},calm.matches?0:380);};rep.append(b);}};
const hello=()=>{thread.innerHTML='';add('Your Swift has a leaking air hose. The engine is adding about 8% more fuel than this cab normally needs.');add('Get it checked this week. Want me to hold a slot at the garage?');ask([['Yes, hold a slot',days],['What is an air hose?',what],['Not now',later]]);};
const days=()=>{add('When can this cab be off the road for an hour?');ask([['Saturday morning',()=>held('Saturday, 10:00')],['Monday evening',()=>held('Monday, 17:00')]]);};
const what=()=>{add('It carries clean air from the filter to the engine. A split lets extra air in, so the engine adds fuel to balance it. It’s usually a quick job.');ask([['Hold a slot',days],['Not now',later]]);};
const later=()=>{add('No problem. I’ll remind you on Friday, or sooner if it gets worse.');ask([['Hold a slot after all',days],['Start again',hello]]);};
const held=t=>{add(`Held for ${t}. I’ll tell the driver, and send the garage the readings so they know where to look.`);ask([['Start again',hello]]);};
hello();

/* plates */
let pick=0;const wall=CABS.map(c=>({c,f:FAULTS[c.fault]})).sort((a,b)=>(b.f?.rank||0)-(a.f?.rank||0));
function plates(){const{c,f}=wall[pick];$('#big').innerHTML=`<span class="plate xl${f?'':' dim'}">${c.id}</span><div><div><b>${c.car}. ${f?f.short:'Running well'}.</b><p>${f?`Get it to a garage ${f.when}.`:'All readings sit inside normal. Nothing to do.'}</p></div>${f?`<a class="btn y" href="#fleet">See it in the app</a>`:''}</div>`;
  $('#plates').innerHTML=wall.map(({c,f},i)=>`<button data-i="${i}" aria-pressed="${i===pick}"><span class="plate dim">${c.id}</span><span class="${f?'warn':''}">${f?f.short:'Running well'}</span></button>`).join('');}
$('#plates').onclick=e=>{const b=e.target.closest('button');if(b){pick=+b.dataset.i;plates();$(`#plates [data-i="${pick}"]`).focus();}};plates();

/* the driver's screen */
{const el=$('#drv'),chips=$('#drv-c');let at=1,safe=0;
const SC=[['Running well',()=>driverScreen('ok','All good','Nothing to do. Drive on.','Next service in 4,200 km')],['Air hose leaking',()=>driverScreen('warn','Air hose leaking','Safe to finish this trip. Asha has the details.','Garage this week')],['Hard hit',()=>safe?driverScreen('ok','Glad you’re okay','Asha knows it was a false alarm.','Nobody else was messaged'):driverScreen('stop','Are you okay?','Press select if you are.','Sunita is messaged in 15 seconds')]];
const paint=()=>{el.innerHTML=SC[at][1]();chips.innerHTML=SC.map(([t],i)=>`<button data-i="${i}" aria-pressed="${i===at}">${t}</button>`).join('');};
const to=i=>{at=(i+SC.length)%SC.length;safe=0;paint();};
chips.onclick=e=>{const b=e.target.closest('button');if(b){to(+b.dataset.i);$(`#drv-c [data-i="${at}"]`).focus({preventScroll:true});}};
$('#drv-prev').onclick=()=>to(at-1);$('#drv-next').onclick=()=>to(at+1);$('#drv-sel').onclick=()=>{if(at===2){safe=1;paint();}};paint();}

/* a crash: 15 seconds to answer, then the message goes */
{const hc=$('#hc'),hs=$('#hc-say'),hb=$('#hc-b'),hm=$('#hc-m'),sec=$('.hit');let t=0,left=WAIT;
const say=(st,line,B)=>{sec.dataset.st=st;hs.textContent=line;const had=hb.contains(document.activeElement);hb.innerHTML='';B.forEach(([x,k,f])=>{const b=document.createElement('button');b.className='btn '+k;b.textContent=x;b.onclick=f;hb.append(b);});if(had)hb.firstChild?.focus({preventScroll:true});};
const msg=ok=>{hm.innerHTML=ok?'<small>To Sunita</small><p>Nothing. Ramesh is okay, so she never gets a scare.</p>':'<small>To Sunita, Ramesh’s wife</small><p>Ramesh’s cab RJ 15 AB 1234 may have crashed near Kotputli on NH 48 at 18:45. We asked if everything is okay and got no answer. Please call Ramesh now. If nobody picks up, call 112.</p>';};
const end=ok=>{clearInterval(t);t=0;msg(ok);say(ok?'ok':'sent',ok?'He answered. The countdown stops.':'No answer. Sunita has the message.',[['Start again','k',go]]);};
const go=()=>{clearInterval(t);left=WAIT;hc.textContent=left;msg(0);say('ask','Ramesh, are you okay?',[['I’m okay','k',()=>end(1)],['Don’t answer','w',()=>{left=0;hc.textContent=0;end(0);}]]);t=setInterval(()=>{hc.textContent=--left;if(left<=0)end(0);},1000);};
msg(0);say('','seconds to answer.',[['Start the countdown','k',go]]);}

/* 151 cars */
const dots=$('#dots');{const cols={};let h='';CARS.forEach(v=>{const b=Math.min(23,Math.floor(v/10)),n=cols[b]=(cols[b]||0)+1;h+=`<i style="--x:${b};--y:${n}" data-v="${v}"${v>100?' class="out"':''}></i>`;});dots.innerHTML=h+'<span class="lim">Alert</span><span class="ax">Hasn’t moved</span><span class="ax r">Moved a lot</span>';}
dots.onpointermove=dots.onpointerdown=e=>{const i=e.target.closest('i');if(!i)return;$$('i.on',dots).forEach(x=>x.classList.remove('on'));i.classList.add('on');const v=+i.dataset.v;$('#dot-say').textContent=v>100?'This car moved well away from its own normal. Beacon would have messaged its owner.':v<1?'This car never moved away from its own normal. Beacon would stay quiet.':`This car went ${v}% of the way to an alert, then stopped. Beacon would stay quiet.`;};

/* faults we hid: the hole in the hose is drawn to scale */
{const T=$('#tests'),kinds=$('#ts-k'),size=$('#ts-s'),pct=$('#ts-p'),pic=$('#ts-pic'),lab=$('#ts-l'),say=$('#ts-n'),why=$('#ts-w');let k='leak',at={leak:1,low:1,high:1};
const hose=mm=>`<svg viewBox="0 0 640 250" aria-hidden="true"><defs><linearGradient id="hs" x2="0" y2="1"><stop stop-color="#4a4843"/><stop offset=".22" stop-color="#8b877d"/><stop offset=".55" stop-color="#45433f"/><stop offset="1" stop-color="#232322"/></linearGradient></defs><rect y="62" width="640" height="132" fill="#262625"/>${Array.from({length:14},(_,i)=>`<rect x="${i*48-18}" y="48" width="33" height="160" rx="14" fill="url(#hs)"/>`).join('')}<circle cx="320" cy="128" r="${mm*9+8}" fill="#151515"/><circle cx="320" cy="128" r="${mm*9}" fill="#ffc60a"/></svg>`;
const meter=(v,up)=>`<svg viewBox="0 0 640 250" aria-hidden="true"><path d="M110 200a210 210 0 0 1 420 0" fill="none" stroke="#3a3936" stroke-width="34"/><path d="M320 200V34" stroke="#b9b5ac" stroke-width="5" stroke-dasharray="4 12" stroke-linecap="round"/><g transform="rotate(${(up?1:-1)*v*3.4} 320 200)" class="ndl"><path d="M320 200V52" stroke="#ffc60a" stroke-width="15" stroke-linecap="round"/></g><circle cx="320" cy="200" r="19" fill="#ffc60a"/></svg>`;
const paint=()=>{const t=TESTS[k],i=at[k];kinds.innerHTML=Object.entries(TESTS).map(([q,x])=>`<button data-k="${q}" aria-pressed="${q===k}">${x.n}</button>`).join('');size.max=t.s.length-1;size.value=i;size.style.setProperty('--f',i/(t.s.length-1)*100+'%');size.setAttribute('aria-valuetext',t.s[i]+t.u);lab.textContent=k==='leak'?`A ${t.s[i]} mm hole in the air hose`:`The air sensor reads ${t.s[i]}% too ${k}`;pct.textContent=t.p[i]+'%';pic.innerHTML=k==='leak'?hose(t.s[i]):meter(t.s[i],k==='high');
 say.textContent=t.p[i]<60?'Too small to catch every time. It usually shows once it grows.':'Caught within ten trips.';why.innerHTML=[['Right',t.why[0],'y'],['Not sure',t.why[1],'g'],['Wrong',t.why[2],'r']].filter(x=>x[1]).map(([n,v,c])=>`<li class="${c}" style="--v:${v}"><b>${v}%</b><span>${n}</span></li>`).join('');};
kinds.onclick=e=>{const b=e.target.closest('button');if(b){k=b.dataset.k;paint();$(`#ts-k [data-k="${k}"]`).focus({preventScroll:true});}};size.oninput=()=>{at[k]=+size.value;paint();};paint();}

/* price */
{const kit=v=>`<b>${v.n}</b><strong>${inr(v.p)}</strong><small>${v.d}</small>`;$('#pro').innerHTML=kit(KITS.pro);$('#kits').innerHTML=[KITS.lite,KITS.screen].map(v=>`<li>${kit(v)}</li>`).join('');$('#own').textContent=`Pro is ${inr(OWN.p)} from a partner garage, with the first year of service. After that it’s ${inr(OWN.y)} a year.`;}$('#fee').textContent=inr(FEE);

$('#team-list').innerHTML=TEAM.map(([t,f])=>`<li><img src="img/${f}.jpg" alt="" loading="lazy" width="640" height="640"><span>${t}</span></li>`).join('');
}
