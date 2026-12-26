// Shared state for both sides of the app. Owner and insurer read and change the same record, saved in this browser.
const KEY='beacon-demo-3';
const pad=n=>String(n).padStart(2,'0'),iso=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`,day=n=>{const d=new Date();d.setDate(d.getDate()+n);return iso(d);};
const nice=s=>{const[y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:y===new Date().getFullYear()?undefined:'numeric'});};
const week=s=>{const[y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('en-IN',{weekday:'long'});};
const clock=()=>{const d=new Date();return pad(d.getHours())+':'+pad(d.getMinutes());};
const inr=n=>'₹'+Math.round(n).toLocaleString('en-IN'),num=(n,d=0)=>n.toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d});
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rng=s=>{let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return()=>{h=Math.imul(h^h>>>15,2246822507);h=Math.imul(h^h>>>13,3266489909);return((h^=h>>>16)>>>0)/4294967296;};};

function makeTrips(c){
  const r=rng(c.id),out=[];
  for(let i=0;i<38;i++){
    const[name,km0]=ROUTES[Math.floor(r()*ROUTES.length)],km=Math.round(km0*(.94+r()*.12)),slip=(1-c.skill)*(.5+r()),harsh=Math.round(slip*6),speeding=Math.round(slip*9),idle=Math.round((4+r()*10)*(1.6-c.skill)),
      kml=c.kml*(1.04-slip*.16)*(km>100?1.05:.93),score=Math.max(35,Math.min(99,Math.round(100-harsh*8-speeding*2.2-idle*.4)));
    out.push({id:c.id+'-'+i,name,km,min:Math.round(km/(km>100?58:26)*60),litres:+(km/kml).toFixed(1),score,harsh,speeding,idle,ago:Math.floor(i*1.45+r()*.9),seed:Math.floor(r()*1e6)});
  }
  return out;
}
const TRIPLOG={};const tripsOf=c=>TRIPLOG[c.id]??=(c.fresh?[]:makeTrips(c));
const scoreOf=c=>{const t=tripsOf(c);return t.length?Math.round(t.reduce((a,b)=>a+b.score,0)/t.length):0;};
const nightOf=c=>Math.round(rng(c.id+'n')()*34);
// speed trace for one trip or clip
function trace(seed,long){const r=rng('t'+seed),a=[];let v=0,go=30;for(let i=0;i<64;i++){if(i%7===0)go=r()<.16?0:(long?48:18)+r()*(long?42:34);v+=(go-v)*.42+(r()-.5)*4;a.push(Math.max(0,Math.round(v)));}a[0]=0;a[63]=0;a[62]=Math.min(a[62],12);return a;}
const CRASH=[54,55,55,55,54,53,50,46,40,34,27,21,6,1,0,0,0,0,0,0,0],NEAR=[48,49,50,50,50,49,47,38,27,17,11,9,12,18,24,29,33,36,38,40,41];
// a crash the plug felt, once its messages have gone out, is saved as a moment too
const felt=c=>S.crashes.filter(x=>x.cab===c.id&&x.st==='sent').map(x=>({id:x.id,t:'Crash near '+placeOf(c),kind:'crash',ago:Math.max(0,Math.round((Date.parse(day(0))-Date.parse(x.d))/864e5)),at:x.at,sp:CRASH,to:x.to}));
const placeOf=c=>PLACES[c.id]||'its last known spot',helpOf=c=>c.help??=(HELP[c.id]||[]).map(x=>({...x}));
const clipsOf=c=>[...felt(c),...saved(c)];
const saved=c=>c.fresh?[]:c.id==='RJ 15 AB 1234'?[{id:'crash',t:'Crash at the junction',kind:'crash',ago:3,at:'18:45',sp:CRASH},{id:'near',t:'Near miss, hard braking',kind:'near',ago:8,at:'09:12',sp:NEAR},{id:'d1',t:'Delhi to Pilani',kind:'drive',ago:5,at:'11:20',sp:trace(7,1)}]
  :[{id:'near',t:'Near miss, hard braking',kind:'near',ago:6,at:'20:05',sp:NEAR.map((v,i)=>Math.round(v*(.9+(c.id.charCodeAt(4)%5)/20)))},{id:'d1',t:tripsOf(c)[0]?.name||'Last trip',kind:'drive',ago:1,at:'08:14',sp:trace(c.id.length+c.year,1)}];
const daysAgo=n=>n===0?'Today':n===1?'Yesterday':nice(day(-n));

const seed=()=>({v:2,cabs:CABS.map(c=>({...c,wear:WEAR.map(([n,l,u],i)=>({n,life:l,used:Math.round(l*Math.min(.97,u*(.55+rng(c.id+n)()*.62)))})),service:[{d:day(-19),w:'Oil change',g:GARAGES[0],c:1200},{d:day(-48),w:'Brake inspection',g:GARAGES[1],c:500},{d:day(-92),w:'Tyre rotation',g:GARAGES[2],c:800}],checked:'2 min ago'})),
  cur:'RJ 15 AB 1234',alerts:[
    {id:1,to:'owner',cab:'RJ 15 AB 1234',fault:'air',at:'09:40',d:day(0),read:0},
    {id:2,to:'owner',cab:'HR 55 T 4821',fault:'battery',at:'06:15',d:day(0),read:0},
    {id:3,to:'owner',text:'BharatShield is asking to see data from RJ 15 AB 1234.',go:'sharing',at:'17:30',d:day(-1),read:0}],
  crashes:[],bookings:[],checks:[{cab:'DL 1Z C 7306',fault:'Weak battery',v:'right',d:day(-31)},{cab:'UP 16 DT 2290',fault:'Air leak',v:'wrong',d:day(-24)},{cab:'HR 38 X 9054',fault:'Air leak',v:'right',d:day(-12)}],
  asks:[{id:'a1',cab:'RJ 15 AB 1234',who:'Gupta Cabs',fields:['score','trips','faults','odo'],days:30,why:'To work out next year’s premium',st:'sent',d:day(-1)},
    {id:'a2',cab:'DL 3C AB 5678',who:'Gupta Cabs',fields:['score','odo'],days:90,why:'Renewal discount',st:'approved',ok:['score','odo'],d:day(-40),until:day(50)},
    {id:'a3',cab:'UP 32 KL 6640',who:'Meena Kapoor',fields:['score'],days:30,why:'Renewal quote',st:'draft',d:day(-2)},
    {id:'a4',cab:'DL 5S BT 4412',who:'Deepa Nair',fields:['score','trips'],days:30,why:'Claim history check',st:'denied',d:day(-9)}],
  claims:[
    {id:'BC-2041',cab:'RJ 14 CK 7781',who:'Priya Mehta',type:'Someone hit us',amt:124000,note:'Rear-ended at a signal. Bumper, boot lid and tail lamp.',st:'review',d:day(-4),clip:'near',sp:[32,33,34,33,31,28,22,15,8,3,0,0,0,0,0,0,0,0,0,0,0],fields:['clip','speed','engine','score']},
    {id:'BC-2036',cab:'HR 26 DQ 5517',who:'Sunita Rao',type:'Parking damage',amt:18000,note:'Dent on the left door.',st:'disputed',reason:'The cab was moving at the time given on the form.',d:day(-13),clip:'near',sp:NEAR,fields:['speed']},
    {id:'BC-2029',cab:'RJ 45 CB 3108',who:'Ajay Verma',type:'Collision',amt:42000,note:'Hit a divider in fog.',st:'approved',d:day(-21),clip:'crash',sp:CRASH,fields:['clip','speed','engine']}],
  price:{base:12000,score:true,codes:true,night:false,per:800,m:[.75,.92,1.10,1.35]},pub:{base:12000,score:true,codes:true,night:false,per:800,m:[.75,.92,1.10,1.35]},pubAt:'',
  set:{owner:'Gupta Cabs',name:'Asha',driver:true,lang:'en',quiet:false,petrol:100},n:10});

let S;
const isObj=x=>x&&typeof x==='object';
try{const j=JSON.parse(localStorage.getItem(KEY));S=isObj(j)&&j.v===2&&Array.isArray(j.cabs)&&j.cabs.length?{...seed(),...j}:seed();}catch{S=seed();}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S));}catch{}};
const cab=id=>S.cabs.find(c=>c.id===id),cur=()=>cab(S.cur)||S.cabs[0];
const nid=()=>'x'+(S.n++);
const bookingOf=c=>S.bookings.find(b=>b.cab===c.id&&!b.done);
const urgency=c=>{const f=FAULTS[c.fault];return f?f.rank*10-(bookingOf(c)?5:0):0;};
const healthLine=c=>{const f=FAULTS[c.fault];return f?f.short:'Running well';};
const readOf=(c,p)=>{const f=FAULTS[c.fault];return f&&f.part===p.id?f.val:+(p.val+(p.id==='hose'?(rng(c.id)()-.5)*4:p.id==='battery'?(rng(c.id+'b')()-.5)*.3:p.id==='cooling'?Math.round((rng(c.id+'c')()-.5)*6):p.id==='cat'?(rng(c.id+'x')()-.5)*.12:0)).toFixed(p.id==='cat'?2:p.id==='hose'||p.id==='battery'?1:0);};
// a cab's fuel correction is judged against its own normal, not one limit for every car
const partOf=(c,p)=>{if(p.id!=='hose')return p;const n=+(p.val+(rng(c.id)()-.5)*4).toFixed(1);return{...p,lo:+(n-3.1).toFixed(1),hi:+(n+3.1).toFixed(1)};};
const quietNow=()=>{const h=new Date().getHours();return S.set.quiet&&(h>=22||h<7);};
function message(a){const c=cab(a.cab),f=FAULTS[a.fault];if(!f)return a.text||'';const car=c?c.car:'cab';return UI==='hi'||a.lang==='hi'||(!a.lang&&S.set.lang==='hi')?`${a.cab} ${f.hi}`:`Your ${car} ${f.en}`;}
function alertFor(c){const f=FAULTS[c.fault];if(!f)return;S.alerts=S.alerts.filter(a=>!(a.cab===c.id&&a.fault));S.alerts.unshift({id:nid(),to:'owner',cab:c.id,fault:c.fault,lang:S.set.lang,at:clock(),d:day(0),read:0,held:quietNow()&&f.rank<5});}
const kitOf=c=>KITS[c.kit]?c.kit:KIT0[c.id]||'lite',seesIt=c=>kitOf(c)!=='lite';
const crashText=(c,at)=>UI==='hi'||S.set.lang==='hi'?`${inHindi(c.driver)} की गाड़ी ${c.id} का शायद एक्सीडेंट हुआ है। समय ${at}, जगह ${inHindi(placeOf(c))}। ड्राइवर ने जवाब नहीं दिया। अभी फ़ोन करें। जवाब न मिले तो 112 पर कॉल करें।`:`${c.driver}’s cab ${c.id} may have crashed near ${placeOf(c)} at ${at}. We asked if everything is okay and got no answer. Please call ${c.driver} now. If nobody picks up, call 112.`;
const tell=(to,text,go)=>S.alerts.unshift({id:nid(),to,text,go,at:clock(),d:day(0),read:0});
const unread=side=>S.alerts.filter(a=>a.to===side&&!a.read).length;
// what the insurer is allowed to see for a cab
const grant=id=>S.asks.find(a=>a.cab===id&&a.st==='approved'&&a.until>=day(0));
const customers=()=>[...S.cabs.map(c=>{const g=grant(c.id);return{n:S.set.owner,mine:1,id:c.id,car:c.car,score:scoreOf(c),codes:c.fault&&c.fault!=='service'?1:0,odo:c.odo,night:nightOf(c),share:g?g.ok:[]};}),...PEOPLE.map(p=>{const g=S.asks.find(a=>a.cab===p.id&&a.st==='approved');return{...p,share:[...new Set([...p.share,...(g?.ok||[])])]};})];
const band=s=>s>=85?0:s>=70?1:s>=55?2:3,BANDS=['85 and up','70 to 84','55 to 69','Under 55'],RISK=['Low','Low','Medium','High'];
const premium=(p,q)=>{const see=k=>p.share.includes(k);let v=q.base*(q.score&&see('score')?q.m[band(p.score)]:1);if(q.codes&&see('faults'))v+=q.per*p.codes;if(q.night&&see('trips')&&p.night>30)v*=1.05;return v;};

// evidence seal: a SHA-256 fingerprint of everything in the packet
const packet=c=>JSON.stringify({id:c.id,cab:c.cab,amt:c.amt,type:c.type,d:c.d,sp:c.sp,fields:c.fields});
async function seal(txt){try{const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(txt));return[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');}catch{const a=rng(txt);return Array.from({length:8},()=>Math.floor(a()*4294967296).toString(16).padStart(8,'0')).join('');}}
Promise.all(S.claims.filter(c=>!c.seal).map(async c=>{c.seal=await seal(packet(c));})).then(save);
