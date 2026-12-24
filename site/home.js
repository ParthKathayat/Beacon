// The website: hero slider, 52 trips, the chat, the plates, the test results and the price.
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion: reduce)');
// one 3D car for the whole site. Pages ask for it here; pictures stand in until it has loaded, or if it can't.
let stageNow=null;
function stage(el,o){stageNow={el,o};if(window.Car)window.Car.mount(el,o);}
function carSet(o){if(stageNow)Object.assign(stageNow.o,o);window.Car?.set(o);}
addEventListener('car:module',()=>{if(stageNow)window.Car.mount(stageNow.el,stageNow.o);});

{
/* hero */
const hero=$('.hero'),pull=$('#pull'),lab=$('#pull-l');
let k=0,auto=0;
function setPull(v,live){k=v;pull.value=v*100;const open=v>.5;hero.dataset.open=open?1:0;hero.style.setProperty('--k',v);pull.style.setProperty('--f',v*100+'%');lab.textContent=open?'Push it back together':'Pull the cab apart';pull.setAttribute('aria-valuetext',v<.05?'Whole':v>.95?'In pieces':Math.round(v*100)+' percent apart');$('#h-shut').setAttribute('aria-hidden',open);$('#h-open').setAttribute('aria-hidden',!open);carSet({k:v,live,faults:v>.3?['hose']:[]});}
pull.oninput=()=>{cancelAnimationFrame(auto);setPull(pull.value/100,true);};
lab.onclick=e=>{e.preventDefault();const to=k>.5?0:1,from=k,t0=performance.now();cancelAnimationFrame(auto);if(calm.matches)return setPull(to);const go=t=>{const p=Math.min(1,(t-t0)/1100),e=1-Math.pow(1-p,4);setPull(from+(to-from)*e,true);if(p<1)auto=requestAnimationFrame(go);};auto=requestAnimationFrame(go);};
window.heroCar=()=>{stage($('#hero-car'),{view:'hero',k,g:0,faults:k>.3?['hose']:[],plate:'RJ 15 AB 1234',sel:'',run:0,drag:innerWidth>820});};
setPull(0);

/* 52 trips: the taxi is the slider */
const typ=TRIPS.map((_,i)=>{const a=TRIPS.slice(Math.max(0,i-9),i+1).sort((x,y)=>x-y),n=a.length;return n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2;});
const box=$('#trace'),svg=$('svg',box),range=$('#trip'),side=$('#side'),flag=$('#flag'),play=$('#play'),say=$('#trip-say');
let trip=24,timer=0;
function draw(){
  const w=svg.clientWidth,h=svg.clientHeight;if(!w)return;const sm=w<700,X=i=>20+i*(w-40)/51,Y=v=>h-14-(v-2)*(h-40)/21,p=(a,o)=>a.map((v,i)=>(i?'L':'M')+X(i+o).toFixed(1)+' '+Y(v).toFixed(1)).join('');
  let g=`<path d="M0 ${Y(10)}H${w}" stroke="#151515" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/><text x="${sm?w:0}" y="${Y(10)+(sm?21:-12)}"${sm?' text-anchor="end"':""}>${sm?"10%":"10%, where Beacon speaks up"}</text>`;
  TRIPS.forEach((v,i)=>g+=`<circle cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="${sm?2.6:4.5}" opacity="${i<trip?.5:.16}"/>`);
  g+=`<path d="${p(typ.slice(trip-1),trip-1)}" fill="none" stroke="#151515" stroke-width="${sm?5:9}" stroke-linejoin="round" stroke-linecap="round" opacity=".16"/><path d="${p(typ.slice(0,trip),0)}" fill="none" stroke="#151515" stroke-width="${sm?5:9}" stroke-linejoin="round" stroke-linecap="round"/>`;
  const x=X(trip-1),y=Y(typ[trip-1]);g+=`<path d="M${x} ${trip>=24?46:y}V${h+60}" stroke="#151515" stroke-width="2.5"/><circle cx="${x}" cy="${y}" r="${sm?8:12}" fill="#ffc60a" stroke="#151515" stroke-width="${sm?4:7}"/>`;
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.innerHTML=g;
  flag.textContent=trip<24?'':trip===24?'Trip 24. Beacon sends the alert.':`Trip ${trip}. Alert sent ${DAYS[trip-1]-DAYS[23]} days ago.`;flag.hidden=trip<24;const fw=flag.offsetWidth;flag.style.left=Math.max(0,Math.min(w-fw,x-fw/2))+'px';
  const cw=side.offsetWidth;side.style.left=Math.max(-cw*.08,Math.min(w-cw*.92,x-cw/2))+'px';
}
function setTrip(n){trip=Math.max(1,Math.min(52,n));range.value=trip;range.style.setProperty('--f',(trip-1)/51*100+'%');range.setAttribute('aria-valuetext',`Trip ${trip}, ${typ[trip-1].toFixed(1)} percent`);
  say.textContent=trip<10?'Beacon is still learning this car.':trip<24?'A little higher than it was. Not enough to bother you.':trip===24?`Typical reading ${typ[23].toFixed(1)}%. Time to tell someone.`:trip<52?`Typical reading ${typ[trip-1].toFixed(1)}%. Still out of range.`:'Nine months later, it never settled back.';draw();}
const stop=()=>{clearInterval(timer);timer=0;play.textContent='Play the trips';};
play.onclick=()=>{if(timer)return stop();if(trip>=52)setTrip(1);play.textContent='Pause';timer=setInterval(()=>{if(trip>=52)return stop();setTrip(trip+1);},230);};
range.oninput=()=>{stop();setTrip(+range.value);};
const slide=e=>{const r=box.getBoundingClientRect();stop();setTrip(Math.round((e.clientX-r.left-20)/((r.width-40)/51))+1);};
box.onpointerdown=e=>{box.setPointerCapture(e.pointerId);slide(e);};box.onpointermove=e=>{if(box.hasPointerCapture(e.pointerId))slide(e);};
const roTrip=new ResizeObserver(draw);roTrip.observe(svg);side.complete||side.addEventListener('load',draw);document.fonts?.ready.then(draw);setTrip(24);

/* chat */
const thread=$('#thread'),rep=$('#replies');
const add=(t,me)=>{const li=document.createElement('li');if(me)li.className='me';li.textContent=t;thread.append(li);thread.scrollTop=1e5;};
const ask=o=>{rep.innerHTML='';for(const[t,f]of o){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{add(t,1);rep.innerHTML='';setTimeout(()=>{f();rep.querySelector('button')?.focus({preventScroll:true});},calm.matches?0:380);};rep.append(b);}};
const hello=()=>{thread.innerHTML='';add('Your Swift has a leaking air hose. The engine has been adding extra fuel on 6 of the last 10 trips.');add('Get it checked this week. Want me to hold a slot at the garage?');ask([['Yes, hold a slot',days],['What is an air hose?',what],['Not now',later]]);};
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

/* 151 cars */
const dots=$('#dots');{const cols={};let h='';CARS.forEach(v=>{const b=Math.min(23,Math.floor(v)),n=cols[b]=(cols[b]||0)+1;h+=`<i style="--x:${b};--y:${n}" data-v="${v}"${v>10?' class="out"':''}></i>`;});dots.innerHTML=h+'<span class="lim">10%</span><span class="ax">0%</span><span class="ax r">23%</span>';}
dots.onpointermove=dots.onpointerdown=e=>{const i=e.target.closest('i');if(!i)return;$$('i.on',dots).forEach(x=>x.classList.remove('on'));i.classList.add('on');const v=+i.dataset.v,n=CARS.filter(x=>x<=v).length;$('#dot-say').textContent=v>10?`This car’s typical correction is ${v}%. Beacon would have messaged its owner.`:`This car’s typical correction is ${v}%. That’s normal, and Beacon would stay quiet.`;};

/* price */
const n=$('#cabs-n');function price(){const c=+n.value,t=c*(2799+3000),b=Math.ceil(t/15000);$('#n-out').textContent=c;n.style.setProperty('--f',(c-1)/299*100+'%');$('#total').textContent=inr(t);$('#pays').textContent=`It pays for itself if it prevents ${b} breakdown${b>1?'s':''} across ${c>1?`those ${c} cabs`:'that cab'}. We estimate ₹15,000 for each one.`;}n.oninput=price;price();

$('#team-list').innerHTML=TEAM.map((t,i)=>`<li><img src="img/team${i}.jpg" alt="" loading="lazy" width="200" height="200"><span>${t}</span></li>`).join('');
}
